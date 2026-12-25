from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI,HTTPException,Depends
from fastapi.security import HTTPBearer,HTTPAuthorizationCredentials
from app.database import get_order_by_id
from app.database import get_order_by_customer
from app.auth import verify_access_token

from pydantic import BaseModel
from app.database import get_customer_by_email
from app.auth import create_access_token

from app.database import cancel_order
from app.database import request_return
from app.database import create_refund, get_refund_by_order
from app.llm import run_support_agent


app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str

class LoginRequest(BaseModel):
    email: str
    password: str
    
@app.post("/login")
def login(request: LoginRequest):

    customer = get_customer_by_email(request.email)

    if customer is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if customer["password"] != request.password:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    token = create_access_token(customer["customer_id"])

    return {
        "message": "Login successful",
        "access_token": token,
        "token_type": "bearer"
    }


security = HTTPBearer()


def get_current_customer(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    token = credentials.credentials

    customer_id = verify_access_token(token)

    if customer_id is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return customer_id

@app.get("/")
def home():
    return {
           "message":"Welcome to AI E-commerce Support Agent!"
    }

@app.get("/orders/{order_id}")
def get_order(
    order_id: int,
    customer_id: int = Depends(get_current_customer)
):
    order = get_order_by_customer(order_id,customer_id)

    if order is None:
       raise HTTPException(
           status_code=404,
           detail="Order not found"
       )
     
    return order

@app.post("/orders/{order_id}/cancel")
def cancel_customer_order(
    order_id: int,
    customer_id: int = Depends(get_current_customer)
):

    result = cancel_order(order_id, customer_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    if result == "not_allowed":
        raise HTTPException(
            status_code=400,
            detail="This order cannot be cancelled"
        )

    return {
        "message": "Order cancelled successfully",
        "order_id": order_id,
        "status": "Cancelled"
    }



@app.post("/orders/{order_id}/return")
def return_customer_order(
    order_id: int,
    customer_id: int = Depends(get_current_customer)
):

    result = request_return(order_id, customer_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    if result == "not_allowed":
        raise HTTPException(
            status_code=400,
            detail="This order is not eligible for return"
        )

    return {
        "message": "Return request submitted successfully",
        "order_id": order_id,
        "status": "Return Requested"
    }


@app.post("/orders/{order_id}/refund")
def initiate_refund(
    order_id: int,
    customer_id: int = Depends(get_current_customer)
):

    result = create_refund(order_id, customer_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    if result == "not_allowed":
        raise HTTPException(
            status_code=400,
            detail="Return must be requested before refund"
        )

    if result == "already_exists":
        raise HTTPException(
            status_code=400,
            detail="Refund already exists"
        )

    return {
        "message": "Refund initiated successfully",
        "refund": result
    }


@app.post("/chat")
def chat_with_agent(
    request: ChatRequest,
    customer_id: int = Depends(get_current_customer)
):

    response = run_support_agent(
        request.message,
        customer_id
    )

    return {
        "assistant": "Ava",
        "response": response
    }