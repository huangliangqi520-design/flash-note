"""
FlashNote 支付模块
集成 SenWeaver Pay 统一支付SDK
"""

from decimal import Decimal
from datetime import datetime
import os

# 支付配置
PAYMENT_CONFIG = {
    "alipay": {
        "default": {
            "app_id": os.getenv("ALIPAY_APP_ID", ""),
            "app_secret_cert": os.getenv("ALIPAY_PRIVATE_KEY", ""),
            "app_public_cert_path": os.getenv("ALIPAY_APP_CERT_PATH", ""),
            "alipay_public_cert_path": os.getenv("ALIPAY_PUBLIC_CERT_PATH", ""),
            "alipay_root_cert_path": os.getenv("ALIPAY_ROOT_CERT_PATH", ""),
            "notify_url": "http://your-domain.com/api/payment/notify/alipay",
            "return_url": "http://your-domain.com/payment/success",
            "mode": "sandbox"  # 或 "normal"
        }
    },
    "wechat": {
        "default": {
            "mch_id": os.getenv("WECHAT_MCH_ID", ""),
            "mch_secret_key": os.getenv("WECHAT_SECRET_KEY", ""),
            "mch_secret_cert": os.getenv("WECHAT_CERT_PATH", ""),
            "mch_public_cert_path": os.getenv("WECHAT_PUBLIC_CERT_PATH", ""),
            "notify_url": "http://your-domain.com/api/payment/notify/wechat",
            "mp_app_id": os.getenv("WECHAT_MP_APP_ID", ""),
            "mini_app_id": os.getenv("WECHAT_MINI_APP_ID", ""),
            "app_id": os.getenv("WECHAT_APP_ID", ""),
            "mode": "normal"
        }
    }
}

# License 价格配置
LICENSE_PRICES = {
    "standard": {
        "name": "标准版",
        "price": Decimal("199.00"),
        "valid_days": 365,
        "description": "个人用户，无限转写"
    },
    "pro": {
        "name": "专业版",
        "price": Decimal("399.00"),
        "valid_days": 365,
        "description": "专业用户，高级功能"
    },
    "enterprise": {
        "name": "企业版",
        "price": Decimal("999.00"),
        "valid_days": 365,
        "description": "企业用户，私有部署"
    }
}


class PaymentManager:
    """支付管理器"""
    
    def __init__(self):
        self.pay = None
        self._init_payment()
    
    def _init_payment(self):
        """初始化支付SDK"""
        try:
            from senweaver_pay import Pay
            Pay.config(PAYMENT_CONFIG)
            self.pay = Pay
            print("✅ 支付SDK初始化成功")
        except ImportError:
            print("⚠️ senweaver-pay 未安装，支付功能不可用")
            print("   安装命令: pip install senweaver-pay")
        except Exception as e:
            print(f"⚠️ 支付SDK初始化失败: {e}")
    
    def create_order(self, license_type, device_id, email):
        """创建支付订单
        
        Args:
            license_type: License类型 (standard/pro/enterprise)
            device_id: 设备ID
            email: 用户邮箱
            
        Returns:
            dict: {
                "order_no": "订单号",
                "amount": "金额",
                "license_type": "类型",
                "device_id": "设备ID",
                "email": "邮箱"
            }
        """
        if license_type not in LICENSE_PRICES:
            raise ValueError(f"无效的License类型: {license_type}")
        
        price_info = LICENSE_PRICES[license_type]
        order_no = f"FL{datetime.now().strftime('%Y%m%d%H%M%S')}{device_id[:6]}"
        
        return {
            "order_no": order_no,
            "amount": str(price_info["price"]),
            "license_type": license_type,
            "license_name": price_info["name"],
            "device_id": device_id,
            "email": email,
            "description": price_info["description"],
            "valid_days": price_info["valid_days"]
        }
    
    def create_payment(self, order, payment_method="alipay"):
        """创建支付
        
        Args:
            order: 订单信息
            payment_method: 支付方式 (alipay/wechat)
            
        Returns:
            dict: {
                "success": bool,
                "pay_url": "支付链接",
                "qr_code": "二维码（微信）",
                "message": "消息"
            }
        """
        if not self.pay:
            return {
                "success": False,
                "message": "支付功能未初始化，请联系管理员"
            }
        
        try:
            # 使用简化接口创建支付
            response = self.pay.pay(
                channel=payment_method,
                method="web" if payment_method == "alipay" else "native",
                out_trade_no=order["order_no"],
                total_amount=order["amount"],
                subject=f"FlashNote {order['license_name']}",
                body=order["description"],
                notify_url=PAYMENT_CONFIG[payment_method]["default"]["notify_url"]
            )
            
            if response.success:
                return {
                    "success": True,
                    "pay_url": response.pay_url if hasattr(response, 'pay_url') else None,
                    "qr_code": response.qr_code if hasattr(response, 'qr_code') else None,
                    "message": "支付创建成功"
                }
            else:
                return {
                    "success": False,
                    "message": response.message
                }
        
        except Exception as e:
            return {
                "success": False,
                "message": f"支付创建失败: {str(e)}"
            }
    
    def handle_notify(self, channel, headers, body, form_data):
        """处理支付回调
        
        Args:
            channel: 支付渠道 (alipay/wechat)
            headers: 请求头
            body: 请求体
            form_data: 表单数据
            
        Returns:
            dict: {
                "success": bool,
                "out_trade_no": "订单号",
                "status": "支付状态",
                "message": "消息"
            }
        """
        if not self.pay:
            return {"success": False, "message": "支付功能未初始化"}
        
        try:
            channel_instance = self.pay.get_channel(channel)
            callback_response = channel_instance.callback(
                headers=headers,
                raw_body=body,
                form_data=form_data
            )
            
            if callback_response.success:
                return {
                    "success": True,
                    "out_trade_no": callback_response.out_trade_no,
                    "status": callback_response.status,
                    "total_amount": callback_response.total_amount,
                    "pay_time": callback_response.pay_time
                }
            else:
                return {
                    "success": False,
                    "message": "签名验证失败"
                }
        
        except Exception as e:
            return {
                "success": False,
                "message": f"回调处理失败: {str(e)}"
            }
    
    def query_order(self, order_no, channel="alipay"):
        """查询订单状态
        
        Args:
            order_no: 订单号
            channel: 支付渠道
            
        Returns:
            dict: 订单状态信息
        """
        if not self.pay:
            return {"success": False, "message": "支付功能未初始化"}
        
        try:
            from senweaver_pay.types import QueryRequest, PaymentChannel
            
            channel_enum = PaymentChannel.ALIPAY if channel == "alipay" else PaymentChannel.WECHAT
            
            query_request = QueryRequest(
                channel=channel_enum,
                out_trade_no=order_no
            )
            
            response = self.pay.query(query_request)
            
            if response.success:
                return {
                    "success": True,
                    "status": response.status,
                    "total_amount": response.total_amount,
                    "pay_time": response.pay_time
                }
            else:
                return {
                    "success": False,
                    "message": response.message
                }
        
        except Exception as e:
            return {
                "success": False,
                "message": f"查询失败: {str(e)}"
            }
    
    def get_price_list(self):
        """获取价格列表"""
        return [
            {
                "type": key,
                "name": value["name"],
                "price": str(value["price"]),
                "valid_days": value["valid_days"],
                "description": value["description"]
            }
            for key, value in LICENSE_PRICES.items()
        ]


# 全局实例
payment_manager = PaymentManager()


# 使用示例
if __name__ == "__main__":
    print("=" * 60)
    print("FlashNote 支付模块测试")
    print("=" * 60)
    
    # 获取价格列表
    print("\n价格列表:")
    for price in payment_manager.get_price_list():
        print(f"  {price['name']}: ¥{price['price']} / {price['valid_days']}天")
    
    # 创建订单
    print("\n创建测试订单...")
    order = payment_manager.create_order(
        license_type="standard",
        device_id="test-device-123",
        email="user@example.com"
    )
    print(f"订单号: {order['order_no']}")
    print(f"金额: ¥{order['amount']}")
    
    print("\n" + "=" * 60)
