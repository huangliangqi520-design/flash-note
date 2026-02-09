"""
FlashNote 支付API接口
"""

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, EmailStr
from payment_manager import payment_manager
from license_generator import LicenseGenerator
import sqlite3
from datetime import datetime

router = APIRouter(prefix="/payment", tags=["payment"])

# 数据库
DB_PATH = "payments.db"

def init_payment_db():
    """初始化支付数据库"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_no TEXT UNIQUE NOT NULL,
            device_id TEXT NOT NULL,
            email TEXT NOT NULL,
            license_type TEXT NOT NULL,
            amount TEXT NOT NULL,
            status TEXT DEFAULT 'pending',
            license_key TEXT,
            payment_method TEXT,
            created_at TEXT NOT NULL,
            paid_at TEXT
        )
    """)
    conn.commit()
    conn.close()

init_payment_db()


class CreateOrderRequest(BaseModel):
    license_type: str
    device_id: str
    email: EmailStr
    payment_method: str = "alipay"  # alipay 或 wechat


class QueryOrderRequest(BaseModel):
    order_no: str


@router.get("/prices")
async def get_prices():
    """获取价格列表"""
    return {
        "success": True,
        "data": payment_manager.get_price_list()
    }


@router.post("/create-order")
async def create_order(req: CreateOrderRequest):
    """创建支付订单"""
    try:
        # 创建订单
        order = payment_manager.create_order(
            license_type=req.license_type,
            device_id=req.device_id,
            email=req.email
        )
        
        # 保存到数据库
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("""
            INSERT INTO orders (order_no, device_id, email, license_type, amount, payment_method, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            order["order_no"],
            order["device_id"],
            order["email"],
            order["license_type"],
            order["amount"],
            req.payment_method,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))
        conn.commit()
        conn.close()
        
        # 创建支付
        payment_result = payment_manager.create_payment(order, req.payment_method)
        
        if payment_result["success"]:
            return {
                "success": True,
                "data": {
                    "order_no": order["order_no"],
                    "amount": order["amount"],
                    "pay_url": payment_result.get("pay_url"),
                    "qr_code": payment_result.get("qr_code")
                }
            }
        else:
            raise HTTPException(status_code=400, detail=payment_result["message"])
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/query-order")
async def query_order(req: QueryOrderRequest):
    """查询订单状态"""
    try:
        # 从数据库查询
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT * FROM orders WHERE order_no = ?", (req.order_no,))
        row = c.fetchone()
        conn.close()
        
        if not row:
            raise HTTPException(status_code=404, detail="订单不存在")
        order_data = {
            "order_no": row[1],
            "device_id": row[2],
            "email": row[3],
            "license_type": row[4],
            "amount": row[5],
            "status": row[6],
            "license_key": row[7],
            "payment_method": row[8],
            "created_at": row[9],
            "paid_at": row[10]
        }
        
        # 如果未支付，查询支付状态
        if order_data["status"] == "pending":
            payment_status = payment_manager.query_order(
                req.order_no,
                order_data["payment_method"]
            )
        
            if payment_status["success"] and payment_status["status"] == "SUCCESS":
                # 更新订单状态并生成License
                license_key, _ = LicenseGenerator.generate_license(
                    device_id=order_data["device_id"],
                    license_type=order_data["license_type"],
                    valid_days=365
                )
                
                conn = sqlite3.connect(DB_PATH)
                c = conn.cursor()
                c.execute("""
                    UPDATE orders 
                    SET status = 'paid', license_key = ?, paid_at = ?
                    WHERE order_no = ?
                """, (license_key, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), req.order_no))
                conn.commit()
                conn.close()
                
                order_data["status"] = "paid"
                order_data["license_key"] = license_key
        
        return {
            "success": True,
            "data": order_data
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/notify/{channel}")
async def payment_notify(channel: str, request: Request):
    """支付回调通知"""
    try:
        headers = dict(request.headers)
        body = await request.body()
        form_data = dict(await request.form())
        
        # 处理回调
        result = payment_manager.handle_notify(channel, headers, body, form_data)
        
        if result["success"]:
            # 更新订单状态
            order_no = result["out_trade_no"]
            
            # 查询订单
            conn = sqlite3.connect(DB_PATH)
            c = conn.cursor()
            c.execute("SELECT device_id, license_type FROM orders WHERE order_no = ?", (order_no,))
            row = c.fetchone()
            
            if row:
                device_id, license_type = row
                
                # 生成License
                license_key, _ = LicenseGenerator.generate_license(
                    device_id=device_id,
                    license_type=license_type,
                    valid_days=365
                )
                
                # 更新订单
                c.execute("""
                    UPDATE orders 
                    SET status = 'paid', license_key = ?, paid_at = ?
                    WHERE order_no = ?
                """, (license_key, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), order_no))
                conn.commit()
            
            conn.close()
            
            # 返回成功响应
            channel_instance = payment_manager.pay.get_channel(channel)
            return channel_instance.success()
        else:
            return "FAIL"
    
    except Exception as e:
        print(f"回调处理异常: {e}")
        return "FAIL"


@router.get("/test")
async def test_payment():
    """测试支付功能"""
    return {
        "success": True,
        "message": "支付模块运行正常",
        "prices": payment_manager.get_price_list()
    }
