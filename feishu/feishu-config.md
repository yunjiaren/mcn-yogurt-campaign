# 飞书文档接入配置

## 接入方式

通过飞书开放 API（Feishu Open API）实现脚本自动写入飞书文档，**非手动复制粘贴**。

## 前置条件

1. 注册飞书开发者账号：https://open.feishu.cn/
2. 创建企业自建应用（或使用已有应用）
3. 获取以下凭证：
   - **App ID**：应用的唯一标识
   - **App Secret**：应用的密钥
4. 在权限管理中开启以下权限：
   - `docx:document` — 创建和编辑文档
   - `drive:drive` — 云文档读写
   - `contact:contact:readonly` — （可选，手机号分享时需要）

---

## 三种分享模式

脚本支持三种分享方式，覆盖不同业务场景：

| 模式 | 适用场景 | 前置条件 | 效果 |
|------|---------|---------|------|
| **① 公开链接** | 分享给团队/客户快速预览 | 无需额外配置 | 生成公开链接，任何人可打开查看 |
| **② 邮箱分享** | 指定协作者，文档出现在对方云文档 | 需要知道对方飞书邮箱 | 添加对方为协作者，自动出现在其云文档 |
| **③ 手机号分享** | 没有邮箱，想直接写入自己的云文档 | 需添加 `contact:contact:readonly` 权限并发布应用 | 自动查找用户并添加为协作者 |

> 如果手机号查找失败，脚本会自动降级为公开链接模式。

### 模式①：公开链接

通过 PATCH 请求设置文档为公开可查看：

```
PATCH https://open.feishu.cn/open-apis/drive/v1/permissions/{doc_id}/public?type=docx

Body:
{
  "external_access_entity": "open",
  "security_entity": "anyone_can_view",
  "link_share_entity": "anyone_readable"
}
```

适合场景：对外预览、快速分享给客户/团队，无需对方登录飞书。

### 模式②：邮箱分享

通过添加成员 API 将指定邮箱用户设为协作者：

```
POST https://open.feishu.cn/open-apis/drive/v1/permissions/{doc_id}/members?type=docx&need_notification=false

Body:
{
  "member_type": "email",
  "member_id": "user@example.com",
  "perm": "full_access"
}
```

适合场景：内部协作，让指定同事在云文档中直接看到文档。

### 模式③：手机号分享

两步完成：
1. 通过手机号查找用户的 open_id：`GET /open-apis/contact/v3/users?mobiles={phone}`
2. 用 open_id 添加为协作者：`POST .../members` 且 `member_type=openid`

适合场景：用户没有飞书邮箱（如手机号注册），希望文档直接出现在自己的云文档中。

---

## API 调用流程

### Step 1: 获取 tenant_access_token

```
POST https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal

Body:
{
  "app_id": "your_app_id",
  "app_secret": "your_app_secret"
}

Response:
{
  "code": 0,
  "tenant_access_token": "xxxxx",
  "expire": 7200
}
```

### Step 2: 创建文档

```
POST https://open.feishu.cn/open-apis/docx/v1/documents

Headers:
  Authorization: Bearer {tenant_access_token}

Body:
{
  "title": "轻醒酸奶 - 盐汽水阿姨 × 脚本与分镜"
}
```

### Step 3: 写入内容（添加块）

```
POST https://open.feishu.cn/open-apis/docx/v1/documents/{document_id}/blocks/{document_id}/children

Headers:
  Authorization: Bearer {tenant_access_token}

Body:
{
  "children": [
    {
      "block_type": 3,         // 1=page, 2=text, 3=heading1, 4=heading2
      "heading1": {
        "elements": [{"text_run": {"content": "标题内容"}}]
      }
    },
    {
      "block_type": 2,
      "text": {
        "elements": [{"text_run": {"content": "正文内容"}}]
      }
    }
  ]
}
```

> **注意**：block_type 从 1 开始计数：1=page, 2=text, 3=heading1, 4=heading2...

---

## 环境变量配置

在 `feishu/.env` 文件中配置（已配置完成）：

```
FEISHU_APP_ID=cli_a975928387391bc4
FEISHU_APP_SECRET=YChIzlBFSQj1CyUPLXtv6guEzImVfipl
```

## 运行写入脚本

```bash
cd feishu
pip install requests
python feishu-write.py
```

运行后会出现交互式选择：

```
[选择脚本]
  1. 盐汽水阿姨（ASMR轻食风格）
  2. 柯爱林呀_（好物推荐风格）

[选择分享方式]
  1. 公开链接 — 生成分享链接，任何人可查看
  2. 邮箱分享 — 通过邮箱添加协作者，文档出现在对方云文档
  3. 手机号分享 — 通过手机号查找并添加协作者
```

---

## 飞书文档截图

> 运行 `python feishu-write.py` 后，脚本会自动创建飞书文档并写入完整脚本内容。
> 生成后的文档截图可存放在 `feishu/screenshots/` 目录下。

---

## 踩坑记录：从不通到通的全过程

在接入飞书 API 过程中，遇到了多个问题，逐一排查解决：

### 问题 1：document 创建成功，但内容写入失败

**报错信息**：`block not support to create`（code: 1770029）

**原因**：`block_type` 编号错误。飞书 API 的 block_type 从 1 开始计数，我最初错误地将 `paragraph` 映射为 1，`heading1` 映射为 2，但实际上：

| 正确映射 | 错误映射（最初） |
|---------|----------------|
| text = **2** | paragraph = **1** |
| heading1 = **3** | heading1 = **2** |
| heading2 = **4** | heading2 = **3** |

整体偏移了一位，导致 API 无法识别块类型。

**解决**：修正 block_type 映射表，text=2, heading1=3, heading2=4...

---

### 问题 2：python-dotenv 库未安装

**报错信息**：`ModuleNotFoundError: No module named 'dotenv'`

**原因**：脚本依赖 `python-dotenv` 库读取 `.env` 文件，但测试环境中未安装。

**解决**：移除 `python-dotenv` 依赖，改为 Python 原生代码手动解析 `.env` 文件：

```python
def load_env(path):
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip() and "=" in line and not line.startswith("#"):
                key, _, value = line.partition("=")
                os.environ.setdefault(key.strip(), value.strip())
```

---

### 问题 3：Windows 终端 GBK 编码不支持 emoji

**报错信息**：`UnicodeEncodeError: 'gbk' codec can't encode character`

**原因**：Windows 终端使用 GBK 编码，不兼容 emoji 字符（🚀, ✅, ⚠️ 等）。

**解决**：将脚本中的 emoji 替换为纯文本符号（如 `[OK]`, `[!]`, `[完成]`）。

---

### 问题 4：文档创建成功但用户看不见

**现象**：API 返回 code=0，文档已创建，但用户在自己的飞书云文档中找不到。

**原因**：文档是用**应用（机器人）身份**通过 `tenant_access_token` 创建的，所有权属于应用，不归属任何个人用户。因此文档不会自动出现在用户的"我的空间"中。

**解决过程**：

| 尝试 | 结果 |
|------|------|
| ① 设置公开链接 `PATCH .../public` | ✅ 可通过链接访问，但不在云文档中 |
| ② 通过手机号查找用户并添加为协作者 | 需要额外 `contact:contact:readonly` 权限 |
| ③ 添加联系人权限并重新发布应用 | ✅ 查找成功，添加为协作者后出现在"与我共享"中 |

**最终方案**：三种模式覆盖不同场景
- 仅供预览 → 公开链接
- 指定协作者 → 邮箱分享
- 写入自己云文档 → 手机号分享

---

### 问题 5：添加权限后仍未生效

**现象**：在飞书开发者后台添加了 `contact:contact:readonly` 权限，但 API 仍报 `Access denied`。

**原因**：添加权限后，还需要在"版本管理与发布"中**创建新版本并重新发布**，否则新权限不会生效。

**解决**：创建新版本 → 填写更新说明 → 点击发布 → 等待审批完成。

---

## 注意事项

1. **Token 有效期**：`tenant_access_token` 有效期为 2 小时，过期需重新获取
2. **频率限制**：飞书 API 有频率限制，建议控制在 100 次/分钟以内
3. **权限配置**：新增权限后必须重新发布应用才能生效
4. **网络要求**：确保运行环境可以访问 open.feishu.cn
5. **联系人人权限**：手机号分享模式需要 `contact:contact:readonly` 权限