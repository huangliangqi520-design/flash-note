import hashlib
import hmac
import base64
import json
from datetime import datetime, timedelta

class LicenseGenerator:
    """License生成器"""
    
    # 密钥（生产环境应该保密存储）
    SECRET_KEY = "FlashNote-Secret-Key-2026-DO-NOT-SHARE"
    
    @staticmethod
    def generate_license(device_id, license_type="standard", valid_days=365):
        """生成License
        
        Args:
            device_id: 设备ID
            license_type: License类型 (standard/pro/enterprise)
            valid_days: 有效天数 (365=1年, -1=永久)
            
        Returns:
            str: License密钥
        """
        # 生成过期时间
        if valid_days == -1:
            expire_date = "9999-12-31"
        else:
            expire_date = (datetime.now() + timedelta(days=valid_days)).strftime("%Y-%m-%d")
        
        # License数据
        license_data = {
            "device_id": device_id,
            "type": license_type,
            "expire_date": expire_date,
            "issued_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        # 生成签名
        data_str = json.dumps(license_data, sort_keys=True)
        signature = hmac.new(
            LicenseGenerator.SECRET_KEY.encode(),
            data_str.encode(),
            hashlib.sha256
        ).hexdigest()[:8]
        
        # 生成License密钥格式：FLASH-{type_code}-{device_hash}-{expire_hash}-{signature}
        type_codes = {"standard": "STD", "pro": "PRO", "enterprise": "ENT"}
        type_code = type_codes.get(license_type, "STD")
        
        device_hash = hashlib.md5(device_id.encode()).hexdigest()[:4].upper()
        expire_hash = hashlib.md5(expire_date.encode()).hexdigest()[:4].upper()
        
        license_key = f"FLASH-{type_code}{device_hash}-{expire_hash}{signature[:4].upper()}-{signature[4:8].upper()}-DATA"
        
        return license_key, license_data
    
    @staticmethod
    def verify_license(license_key, device_id):
        """验证License"""
        try:
            if not license_key or not license_key.startswith("FLASH-"):
                return {"valid": False, "message": "License格式错误", "data": None}
            
            parts = license_key.split('-')
            if len(parts) != 5:
                return {"valid": False, "message": "License格式错误", "data": None}
            
            # 解析License类型
            type_part = parts[1][:3]
            type_map = {"STD": "standard", "PRO": "pro", "ENT": "enterprise"}
            license_type = type_map.get(type_part, "unknown")
            
            # 验证设备ID
            device_hash = hashlib.md5(device_id.encode()).hexdigest()[:4].upper()
            if device_hash not in parts[1]:
                return {"valid": False, "message": "License与当前设备不匹配", "data": None}
            
            return {
                "valid": True,
                "message": "License有效",
                "data": {"type": license_type, "device_id": device_id}
            }
            
        except Exception as e:
            return {"valid": False, "message": f"验证失败: {str(e)}", "data": None}


# 使用示例
if __name__ == "__main__":
    print("=" * 60)
    print("FlashNote License Generator")
    print("=" * 60)
    
    device_id = "abc123def456"
    print(f"\n设备ID: {device_id}")
    
    license_key, license_data = LicenseGenerator.generate_license(
        device_id=device_id,
        license_type="standard",
        valid_days=365
    )
    
    print(f"\nLicense密钥: {license_key}")
    print(f"License数据: {json.dumps(license_data, indent=2, ensure_ascii=False)}")
    
    # 验证
    result = LicenseGenerator.verify_license(license_key, device_id)
    print(f"\n验证结果: {json.dumps(result, indent=2, ensure_ascii=False)}")
