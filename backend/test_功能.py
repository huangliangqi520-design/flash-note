"""
FlashNote 功能测试脚本
"""

print("=" * 60)
print("FlashNote 功能测试")
print("=" * 60)

# 测试1：导入模块
print("\n[测试1] 导入模块...")
try:
    from trial_manager import TrialManager
    print("✅ trial_manager 导入成功")
except Exception as e:
    print(f"❌ trial_manager 导入失败: {e}")

try:
    from license_generator import LicenseGenerator
    print("✅ license_generator 导入成功")
except Exception as e:
    print(f"❌ license_generator 导入失败: {e}")

# 测试2：试用管理器
print("\n[测试2] 试用管理器...")
try:
    manager = TrialManager()
    status = manager.check_trial_status()
    print(f"✅ 试用状态: {status['message']}")
    print(f"   - 是否有效: {status['is_valid']}")
    print(f"   - 剩余天数: {status['days_left']}")
    print(f"   - 剩余分钟: {status['minutes_left']}")
    print(f"   - 设备ID: {manager.get_device_id()}")
except Exception as e:
    print(f"❌ 试用管理器测试失败: {e}")

# 测试3：License生成
print("\n[测试3] License生成...")
try:
    device_id = "test-device-123"
    license_key, license_data = LicenseGenerator.generate_license(
        device_id=device_id,
        license_type="standard",
        valid_days=365
    )
    print(f"✅ License生成成功")
    print(f"   - License: {license_key}")
    print(f"   - 类型: {license_data['type']}")
    print(f"   - 有效期: {license_data['expire_date']}")
except Exception as e:
    print(f"❌ License生成失败: {e}")

# 测试4：License验证
print("\n[测试4] License验证...")
try:
    result = LicenseGenerator.verify_license(license_key, device_id)
    if result['valid']:
        print(f"✅ License验证成功: {result['message']}")
    else:
        print(f"❌ License验证失败: {result['message']}")
except Exception as e:
    print(f"❌ License验证测试失败: {e}")

# 测试5：错误的License
print("\n[测试5] 错误License验证...")
try:
    wrong_license = "FLASH-WRONG-1234-5678-ABCD"
    result = LicenseGenerator.verify_license(wrong_license, device_id)
    if not result['valid']:
        print(f"✅ 正确拒绝错误License: {result['message']}")
    else:
        print(f"❌ 错误：接受了无效License")
except Exception as e:
    print(f"❌ 测试失败: {e}")

print("\n" + "=" * 60)
print("测试完成！")
print("=" * 60)
