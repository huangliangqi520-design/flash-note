import json
import os
from datetime import datetime, timedelta
from pathlib import Path

class TrialManager:
    """试用管理器"""
    
    def __init__(self):
        self.config_dir = Path.home() / ".flashnote"
        self.config_file = self.config_dir / "trial.json"
        self.config_dir.mkdir(exist_ok=True)
        self.trial_data = self._load_trial_data()
    
    def _load_trial_data(self):
        """加载试用数据"""
        if self.config_file.exists():
            with open(self.config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            # 首次使用，创建试用数据
            data = {
                "first_use_time": datetime.now().isoformat(),
                "total_minutes": 0,
                "trial_expired": False,
                "license_key": None,
                "device_id": self._get_device_id()
            }
            self._save_trial_data(data)
            return data
    
    def _save_trial_data(self, data):
        """保存试用数据"""
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def _get_device_id(self):
        """获取设备唯一标识"""
        import platform
        import hashlib
        
        # 使用机器名+用户名生成设备ID
        machine = platform.node()
        user = os.getenv('USERNAME') or os.getenv('USER') or 'unknown'
        device_str = f"{machine}-{user}"
        return hashlib.md5(device_str.encode()).hexdigest()
    
    def check_trial_status(self):
        """检查试用状态
        
        Returns:
            dict: {
                "is_valid": bool,      # 是否可用
                "is_licensed": bool,   # 是否已激活
                "days_left": int,      # 剩余天数
                "minutes_left": int,   # 剩余分钟数
                "message": str         # 提示信息
            }
        """
        # 如果已有License，直接返回有效
        if self.trial_data.get("license_key"):
            return {
                "is_valid": True,
                "is_licensed": True,
                "days_left": -1,
                "minutes_left": -1,
                "message": "已激活专业版"
            }
        
        # 检查试用期
        first_use = datetime.fromisoformat(self.trial_data["first_use_time"])
        now = datetime.now()
        days_passed = (now - first_use).days
        days_left = 7 - days_passed
        
        # 检查使用时长
        total_minutes = self.trial_data["total_minutes"]
        minutes_left = 100 - total_minutes
        
        # 判断是否过期
        if days_left <= 0 or minutes_left <= 0:
            self.trial_data["trial_expired"] = True
            self._save_trial_data(self.trial_data)
            return {
                "is_valid": False,
                "is_licensed": False,
                "days_left": 0,
                "minutes_left": 0,
                "message": "试用已到期，请购买License激活"
            }
        
        return {
            "is_valid": True,
            "is_licensed": False,
            "days_left": days_left,
            "minutes_left": minutes_left,
            "message": f"试用剩余：{days_left}天 或 {minutes_left}分钟"
        }
    
    def add_usage_minutes(self, minutes):
        """添加使用时长"""
        self.trial_data["total_minutes"] += minutes
        self._save_trial_data(self.trial_data)
    
    def activate_license(self, license_key):
        """激活License
        
        Args:
            license_key: License密钥
            
        Returns:
            dict: {"success": bool, "message": str}
        """
        # TODO: 验证License有效性（后续实现）
        if self._verify_license(license_key):
            self.trial_data["license_key"] = license_key
            self.trial_data["trial_expired"] = False
            self._save_trial_data(self.trial_data)
            return {"success": True, "message": "激活成功！"}
        else:
            return {"success": False, "message": "License无效，请检查"}
    
    def _verify_license(self, license_key):
        """验证License（使用真实的验证逻辑）"""
        from license_generator import LicenseGenerator
        
        result = LicenseGenerator.verify_license(license_key, self.get_device_id())
        return result["valid"]
    
    def get_device_id(self):
        """获取设备ID（用于License绑定）"""
        return self.trial_data.get("device_id")


# 使用示例
if __name__ == "__main__":
    manager = TrialManager()
    
    # 检查试用状态
    status = manager.check_trial_status()
    print(f"试用状态: {status}")
    
    # 模拟使用10分钟
    manager.add_usage_minutes(10)
    
    # 再次检查
    status = manager.check_trial_status()
    print(f"使用后状态: {status}")
