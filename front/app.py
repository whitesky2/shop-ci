"""쇼핑몰 화면입니다. app/ 의 코드를 가져다 쓰지 않고, API 에 요청해 받은 값으로 화면을 만듭니다.

실행: 다른 터미널에서 API 서버를 켠 뒤, 실습 폴더(front/ 가 보이는 곳)에서 uv run streamlit run front/app.py
"""

import json
import uuid
from collections.abc import Iterator
from typing import Any

import httpx
import streamlit as st

API_URL = "http://127.0.0.1:8000"  # 쇼핑몰 API 서버의 주소입니다

st.set_page_config(page_title="온라인 쇼핑몰", layout="wide")
st.title("온라인 쇼핑몰")

# ---------- 설명: httpx 와 st.session_state ----------
# httpx: 파이썬에서 HTTP 요청을 보내는 패키지입니다
# st.session_state: Streamlit 이 파일을 다시 실행해도 값이 남는 저장소입니다. 로그인 토큰과 상담 대화를 여기에 둡니다
st.session_state.setdefault("token", None)
st.session_state.setdefault("messages", [])
st.session_state.setdefault("conversation_id", uuid.uuid4().hex)  # 대화를 구분하는 이름. 겹치지 않는 글자로 만듭니다


# ---------- 회원 가입과 로그인 ----------
def login_headers() -> dict[str, str]:
    """로그인한 회원의 토큰을 담은 요청 헤더를 만듭니다."""
    return {"Authorization": f"Bearer {st.session_state.token}"}


def start_conversation() -> None:
    """화면의 상담 대화를 비우고 새 대화를 시작합니다."""
    st.session_state.messages = []
    st.session_state.conversation_id = uuid.uuid4().hex


def log_out() -> None:
    """화면에 저장한 토큰을 지우고 새 대화를 시작합니다."""
    st.session_state.token = None
    start_conversation()


me = None  # 로그인한 회원의 정보. 로그인하지 않았으면 None 입니다
with st.sidebar:
    if st.session_state.token is None:
        login_tab, signup_tab = st.tabs(["로그인", "회원 가입"])
        with login_tab.form("login"):
            login_id = st.text_input("아이디")
            password = st.text_input("비밀번호", type="password")
            if st.form_submit_button("로그인"):
                response = httpx.post(f"{API_URL}/login", json={"login_id": login_id, "password": password})
                if response.status_code == 200:
                    st.session_state.token = response.json()["token"]
                    st.rerun()  # 로그인한 화면으로 다시 그립니다
                st.error("아이디 또는 비밀번호를 확인해 주십시오.")
        with signup_tab.form("signup"):
            new_id = st.text_input("아이디", help="영문 소문자와 숫자 3~20자")
            new_password = st.text_input("비밀번호", type="password", help="8~50자")
            name = st.text_input("이름")
            if st.form_submit_button("가입하기"):
                body = {"login_id": new_id, "password": new_password, "name": name}
                response = httpx.post(f"{API_URL}/signup", json=body)
                if response.status_code == 200:
                    st.success("가입했습니다. 로그인해 주십시오.")
                elif response.status_code == 409:
                    st.error(response.json()["detail"])  # 이미 있는 아이디
                else:
                    st.error("아이디는 영문 소문자와 숫자 3~20자, 비밀번호는 8~50자, 이름은 1~20자로 적습니다.")
    else:
        response = httpx.get(f"{API_URL}/me", headers=login_headers())
        if response.status_code == 401:  # 만료됐거나 맞지 않는 토큰
            log_out()
            st.rerun()
        me = response.json()
        st.write(f"{me['name']} 님")
        st.button("로그아웃", on_click=log_out)


# ---------- 주문과 재고 채우기 요청 보내기 ----------
# on_click 에 넣은 함수는 화면을 다시 그리기 전에 실행됩니다. 그래서 상품 탭에 바뀐 재고가 바로 보입니다
def order(product_number: int) -> None:
    """상품 하나를 주문하고 결과를 알립니다."""
    response = httpx.post(
        f"{API_URL}/orders",
        json={"product_number": product_number, "quantity": 1},
        headers=login_headers(),
    )
    if response.status_code == 200:
        st.toast(f"{response.json()['product_name']} 1개를 주문했습니다.")
    else:
        st.toast(response.json()["detail"])  # 401, 404, 409 일 때 API 가 보낸 안내


def fill_stock(product_number: int, quantity: int) -> None:
    """상품의 재고를 채우고 결과를 알립니다."""
    response = httpx.post(
        f"{API_URL}/admin/products/{product_number}/stock",
        json={"quantity": quantity},
        headers=login_headers(),
    )
    if response.status_code == 200:
        st.toast(f"{response.json()['name']}의 재고가 {response.json()['stock']}개가 됐습니다.")
    else:
        st.toast(response.json()["detail"])


# ---------- 주문 한 건과 취소 버튼 ----------
def show_order(item: dict) -> None:
    """주문 한 건을 보여 줍니다. 취소하지 않은 주문에는 취소 버튼을 함께 보여 줍니다."""
    st.write(f"{item['created_at']}  {item['product_name']}  {item['quantity']}개  {item['status']}")
    if item["status"] == "주문" and st.button("취소", key=f"cancel_{item['order_number']}"):
        response = httpx.post(f"{API_URL}/orders/{item['order_number']}/cancel", headers=login_headers())
        if response.status_code == 200:
            st.rerun()
        st.error(response.json()["detail"])


# ---------- 설명: SSE 받기 ----------
# httpx.stream: 응답이 끝나기를 기다리지 않고, 받은 줄부터 차례로 읽게 합니다
# st.empty: 나중에 내용을 바꿀 수 있는 자리입니다. 같은 자리에 다시 쓰면 앞의 내용이 새 내용으로 바뀝니다
# st.status: 지금 하는 일을 차례로 쌓아 보여 주는 상자입니다. update 로 제목과 상태를 바꿉니다


# ---------- SSE 의 줄을 이벤트로 바꾸기 ----------
def read_events(response: httpx.Response) -> Iterator[tuple[str, dict[str, Any]]]:
    """event 줄과 data 줄을 읽어 (이벤트 이름, 내용) 을 차례로 돌려줍니다."""
    name = ""
    for line in response.iter_lines():
        if line.startswith("event: "):
            name = line.removeprefix("event: ")
        if line.startswith("data: "):
            yield name, json.loads(line.removeprefix("data: "))


# ---------- 답을 받는 대로 보여 주기 ----------
def show_answer(question: str) -> str:
    """질문을 보내고, 받은 글을 바로 화면에 보여 줍니다. 완성된 답을 돌려줍니다."""
    status_box = st.status("답을 준비하고 있습니다", expanded=True)  # 지금 하는 일을 쌓을 상자
    answer_box = st.empty()  # 답을 보여 줄 자리
    answer, name = "", ""
    body = {"question": question, "conversation_id": st.session_state.conversation_id}
    with httpx.stream("POST", f"{API_URL}/chat/stream", json=body, headers=login_headers(), timeout=60) as response:
        if response.status_code != 200:
            status_box.update(label="요청을 처리하지 못했습니다. 잠시 뒤 다시 질문해 주십시오.", state="error")
            return ""
        for name, data in read_events(response):
            if name == "status":
                status_box.write(data["text"])
            elif name == "token":
                answer += data["text"]
                answer_box.write(answer)
            elif name == "done":
                status_box.update(label="답이 도착했습니다", state="complete", expanded=True)
    if name != "done":  # 답을 만들다 오류가 나면 done 없이 끝납니다
        status_box.update(label="답을 끝까지 받지 못했습니다. 잠시 뒤 다시 질문해 주십시오.", state="error")
        return ""
    return answer


products_tab, orders_tab, chat_tab, admin_tab = st.tabs(["상품", "내 주문", "상담", "관리자"])

# ---------- 상품 목록과 쪽 이동 ----------
with products_tab:
    category = st.radio("분류", ["의자", "소파", "조명", "화분"], horizontal=True)
    page = st.number_input("쪽", min_value=1, max_value=3, key=f"page_{category}")  # 분류마다 상품 15개, 한 쪽에 6개
    product_page = httpx.get(f"{API_URL}/products", params={"category": category, "page": page}).json()
    st.caption(f"상품 {product_page['total']}개, {product_page['page']} / {product_page['total_pages']}쪽")
    columns = st.columns(3)
    for index, product in enumerate(product_page["items"]):
        with columns[index % 3].container(border=True):
            st.image(f"{API_URL}{product['image_url']}", width=200)
            st.write(product["name"])
            st.caption(f"재고 {product['stock']}개")
            st.button(
                "주문",
                key=f"order_{product['product_number']}",
                on_click=order,
                args=(product["product_number"],),
                # 로그인하지 않았거나 품절이면 누를 수 없습니다
                disabled=st.session_state.token is None or product["stock"] == 0,
            )

# ---------- 내 주문 ----------
with orders_tab:
    if st.session_state.token is None:
        st.info("로그인하면 내 주문을 볼 수 있습니다.")
    else:
        orders = httpx.get(f"{API_URL}/orders", headers=login_headers()).json()
        if not orders:
            st.info("주문이 없습니다.")
        for item in orders:
            show_order(item)

# ---------- 상담 ----------
with chat_tab:
    if st.session_state.token is None:
        st.info("로그인하면 상담할 수 있습니다.")
    else:
        st.button("새 대화", on_click=start_conversation)
        for message in st.session_state.messages:  # 지난 대화를 다시 보여 줍니다
            st.chat_message(message["role"]).write(message["content"])
        question = st.chat_input("상품이나 내 주문에 대한 질문을 입력합니다")
        if question:
            st.chat_message("user").write(question)
            with st.chat_message("assistant"):
                answer = show_answer(question)
            if answer:
                st.session_state.messages.append({"role": "user", "content": question})
                st.session_state.messages.append({"role": "assistant", "content": answer})

# ---------- 관리자의 재고 채우기 ----------
with admin_tab:
    # 화면에서 숨겨도 요청은 보낼 수 있으므로, API 가 관리자인지 다시 확인합니다
    if me is None or me["role"] != "admin":
        st.info("관리자 계정으로 로그인하면 재고를 채울 수 있습니다.")
    else:
        product_number = st.number_input("상품 번호", min_value=1, max_value=60, value=5)
        quantity = st.number_input("채울 개수", min_value=1, max_value=100, value=10)
        st.button("재고 채우기", on_click=fill_stock, args=(product_number, quantity))
