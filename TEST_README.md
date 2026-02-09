# FlashNote v1.0 - 试用与License系统测试

## ✅ 已完成功能

### 1. 试用机制
- ✅ 7天试用期
- ✅ 100分钟转写时长限制
- ✅ 试用到期后只能查看历史，不能新建
- ✅ 本地存储试用数据（`~/.flashnote/trial.json`）

### 2. License系统
- ✅ License激活功能
- ✅ 设备ID绑定
- ✅ 简单格式验证（`FLASH-XXXX-XXXX-XXXX-XXXX`）
- ⚠️ 服务器验证（待实现）

### 3. API接口
- ✅ `GET /trial/status` - 获取试用状态
- ✅ `POST /license/activate` - 激活License
- ✅ `GET /device/id` - 获取设备ID
- ✅ 转写和摘要接口添加试用检查

## 🚀 测试步骤

### Step 1: 启动后端

双击运行：`启动后端-试用版.bat`

或手动运行：
```bash
cd backend
python main_v2.py
```

### Step 2: 打开测试页面

在浏览器中打开：`license-test.html`

### Step 3: 测试功能

#### 测试1：查看试用状态
- 首次打开会显示"试用中"
- 显示剩余天数和分钟数

#### 测试2：查看设备ID
- 点击"查看设备ID"按钮
- 复制设备ID（购买License时需要）

#### 测试3：激活License
- 输入测试License：`FLASH-TEST-1234-5678-ABCD`
- 点击"激活License"
- 应该显示"激活成功"

#### 测试4：转写功能
- 打开 `FlashNote_v2.html`
- 上传音频文件
- 系统会自动扣除使用时长

## 📁 文件说明

```
flash-note/
├── backend/
│   ├── main_v2.py           # 新版后端（含试用系统）
│   ├── trial_manager.py     # 试用管理器
│   └── ...
├── license-test.html        # License测试页面
├── 启动后端-试用版.bat      # 启动脚本
└── TEST_README.md           # 本文件
```

## 🔧 试用数据位置

试用数据存储在：
- Windows: `C:\Users\你的用户名\.flashnote\trial.json`
- Mac/Linux: `~/.flashnote/trial.json`

### 试用数据结构

```json
{
  "first_use_time": "2026-02-09T18:50:00",
  "total_minutes": 0,
  "trial_expired": false,
  "license_key": null,
  "device_id": "abc123..."
}
```

## 🧪 测试场景

### 场景1：正常试用
1. 首次使用，显示7天试用
2. 转写10分钟音频
3. 剩余时长变为90分钟

### 场景2：试用到期（时间）
1. 修改 `trial.json` 中的 `first_use_time` 为8天前
2. 重启后端
3. 应该显示"试用已到期"
4. 转写功能被禁用

### 场景3：试用到期（时长）
1. 修改 `trial.json` 中的 `total_minutes` 为100
2. 重启后端
3. 应该显示"试用已到期"

### 场景4：激活License
1. 输入有效License
2. 激活成功后，试用限制解除
3. 可以无限制使用

## ⚠️ 待实现功能

### 下一步开发：

1. **License生成器**
   - 根据设备ID生成License
   - 加密算法
   - 有效期管理

2. **服务器验证**
   - License在线验证
   - 防止盗版

3. **支付接口**
   - 微信支付
   - 支付宝
   - 自动发送License

4. **用户管理**
   - 邮箱注册
   - 找回License
   - 设备管理

## 📊 下一步计划

### Week 1-2: 核心功能
- [x] 试用机制
- [x] License系统基础
- [ ] License生成器
- [ ] 支付接口

### Week 3: 测试优化
- [ ] 完整测试
- [ ] Bug修复
- [ ] 性能优化

### Week 4: 上线准备
- [ ] 官网
- [ ] 文档
- [ ] 发布1.0

## 💡 技术细节

### License格式
```
FLASH-XXXX-XXXX-XXXX-XXXX
  |     |     |     |     |
  |     |     |     |     +-- 校验码
  |     |     |     +-------- 设备ID哈希
  |     |     +-------------- 有效期
  |     +-------------------- 版本/类型
  +-------------------------- 固定前缀
```

### 防盗版策略
1. 设备ID绑定（最多3台设备）
2. 在线验证（可选）
3. 代码混淆
4. 定期更新检查

---

## 🎯 测试清单

- [ ] 首次启动显示试用状态
- [ ] 设备ID正确生成
- [ ] License激活成功
- [ ] 试用时长正确扣除
- [ ] 试用到期后功能禁用
- [ ] 激活后功能解锁
- [ ] 重启后状态保持

---

**有问题随时反馈！** 🚀
