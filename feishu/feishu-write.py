#!/usr/bin/env python3
"""
飞书文档写入脚本 — 支持两种分享模式

使用方式：
    python feishu-write.py

前置条件：
    1. 在 .env 中配置 FEISHU_APP_ID 和 FEISHU_APP_SECRET
    2. 安装依赖：pip install requests

API 文档：https://open.feishu.cn/document/server-docs/docs/docx-v1/document/create
"""

import os
import sys
import requests

# ============================================================
# 配置加载
# ============================================================

def load_env(path=".env"):
    if not os.path.exists(path):
        return
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            os.environ.setdefault(key.strip(), value.strip())

script_dir = os.path.dirname(os.path.abspath(__file__))
load_env(os.path.join(script_dir, ".env"))
load_env(".env")

APP_ID = os.getenv("FEISHU_APP_ID", "")
APP_SECRET = os.getenv("FEISHU_APP_SECRET", "")
BASE_URL = "https://open.feishu.cn/open-apis"

# ============================================================
# 飞书 API 函数
# ============================================================

def get_tenant_access_token():
    resp = requests.post(f"{BASE_URL}/auth/v3/tenant_access_token/internal", json={
        "app_id": APP_ID, "app_secret": APP_SECRET
    })
    data = resp.json()
    if data.get("code") != 0:
        raise Exception(f"获取 token 失败: {data}")
    return data["tenant_access_token"]


def create_document(token, title):
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    resp = requests.post(f"{BASE_URL}/docx/v1/documents", headers=headers, json={"title": title})
    data = resp.json()
    if data.get("code") != 0:
        raise Exception(f"创建文档失败: {data}")
    return data["data"]["document"]["document_id"]


def write_blocks(token, doc_id, blocks):
    """批量写入内容块"""
    block_types = {"text": 2, "heading1": 3, "heading2": 4}
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    for text, block_type in blocks:
        payload = {
            "children": [{
                "block_type": block_types.get(block_type, 2),
                block_type: {
                    "elements": [{"text_run": {"content": text}}]
                }
            }]
        }
        resp = requests.post(
            f"{BASE_URL}/docx/v1/documents/{doc_id}/blocks/{doc_id}/children",
            headers=headers, json=payload
        )
        data = resp.json()
        if data.get("code") != 0:
            print(f"  [!] 写入失败 [{text[:20]}...]: {data.get('msg')}")


def share_public_link(token, doc_id):
    """模式A：生成公开分享链接（任何人都能打开）"""
    req_headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    resp = requests.patch(
        f"{BASE_URL}/drive/v1/permissions/{doc_id}/public?type=docx",
        headers=req_headers,
        json={
            "external_access_entity": "open",
            "security_entity": "anyone_can_view",
            "link_share_entity": "anyone_readable"
        }
    )
    return resp.json().get("code") == 0


def share_with_email(token, doc_id, email):
    """模式B：通过邮箱添加协作者"""
    req_headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    resp = requests.post(
        f"{BASE_URL}/drive/v1/permissions/{doc_id}/members?type=docx&need_notification=false",
        headers=req_headers,
        json={"member_type": "email", "member_id": email, "perm": "full_access"}
    )
    data = resp.json()
    if data.get("code") == 0:
        return True
    print(f"  [!] 邮箱分享失败: {data.get('msg')}")
    return False


def share_with_openid(token, doc_id, open_id):
    """模式C：通过 open_id 添加协作者"""
    req_headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    resp = requests.post(
        f"{BASE_URL}/drive/v1/permissions/{doc_id}/members?type=docx&need_notification=false",
        headers=req_headers,
        json={"member_type": "openid", "member_id": open_id, "perm": "full_access"}
    )
    data = resp.json()
    if data.get("code") == 0:
        return True
    print(f"  [!] open_id 分享失败: {data.get('msg')}")
    return False


def lookup_user_by_phone(token, phone):
    """通过手机号查用户 open_id（需要 contact:contact:readonly 权限）"""
    req_headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    resp = requests.get(
        f"{BASE_URL}/contact/v3/users?page_size=1&mobile={phone}",
        headers=req_headers
    )
    data = resp.json()
    if data.get("code") == 0:
        items = data.get("data", {}).get("items", [])
        if items:
            return items[0].get("open_id")
    return None


# ============================================================
# 脚本内容定义
# ============================================================

SCRIPTS = {
    "1": {
        "title": "轻醒轻食酸奶 × 盐汽水阿姨 — 脚本与分镜",
        "blocks": [
            ("轻醒轻食酸奶 × 盐汽水阿姨", "heading1"),
            ("脚本标题", "heading2"),
            ("「独居女生的晨间5分钟：一份高蛋白早餐碗」", "text"),
            ("开头钩子（0-6s）", "heading2"),
            ("闹钟响，晨光洒入。字幕：'6:30 起床' — 叙事性晨间vlog开场", "text"),
            ("主体内容（6-52s）— 叙事线：一个普通工作日的早晨", "heading2"),
            ("6-14s 俯拍：从冰箱取出轻醒轻食酸奶、蓝莓、黄桃，摆上白色台面", "text"),
            ("14-26s 快剪：打开酸奶盖→倒入碗中→撒上水果麦片。字幕依次：'0蔗糖''高蛋白''轻食早餐'", "text"),
            ("26-36s 侧拍特写：勺子舀起拉丝展示浓稠质地。字幕：'5分钟搞定 满满的幸福感'", "text"),
            ("36-44s 中景：端碗到书桌前边吃早餐边工作。字幕引导互动", "text"),
            ("44-52s 包装展示：三口味排列窗台。字幕：'轻醒轻食酸奶·原味/蓝莓/黄桃'", "text"),
            ("产品植入点", "heading2"),
            ("6-14s 冰箱取物日常化 | 14-26s 制作过程+卖点字幕 | 26-36s 质地视觉展示 | 36-44s 早餐场景", "text"),
            ("结尾 CTA（52-60s）", "heading2"),
            ("定格画面：酸奶碗+杂志+咖啡。字幕引导评论 + #轻醒轻食酸奶 #轻食打卡 #早餐吃什么 #独居生活", "text"),
            ("分镜设计（7个镜头·叙事性剪辑）", "heading2"),
            ("1(6s)晨起氛围 | 2(8s)冰箱取食材 | 3(12s)快剪制作 | 4(10s)舀起展示质地 | 5(8s)早餐工作 | 6(8s)产品展示 | 7(8s)结尾CTA", "text"),
            ("合规提醒", "heading2"),
            ("无减肥/治疗/降糖功效承诺 | 无夸大宣传 | 无对比贬低 | 产品名称精确：轻醒轻食酸奶 | 注意：蛋白质含量数据需品牌方确认", "text"),
        ]
    },
    "2": {
        "title": "轻醒轻食酸奶 × 柯爱林呀_ — 脚本与分镜",
        "blocks": [
            ("轻醒轻食酸奶 × 柯爱林呀_", "heading1"),
            ("脚本标题", "heading2"),
            ("「无限回购的健康零食！解馋又没负担」", "text"),
            ("开头钩子（0-8s）", "heading2"),
            ("博主日常场景开场：\"姐妹们，今天给你们分享一个一直在吃的健康零食～\"", "text"),
            ("产品特写：\"就是它，轻醒轻食酸奶，每次去超市都要囤。\"", "text"),
            ("主体内容（8-58s）— 画外音贯穿，节奏型剪辑", "heading2"),
            ("【质地展示8-18s】开盖特写→舀起展示。\"0蔗糖高蛋白，减脂期也可以放心吃。\"", "text"),
            ("【三种口味18-28s】原味→蓝莓→黄桃，快速切换。\"三个口味轮着吃不会腻。\"", "text"),
            ("【办公场景28-40s】下午茶替代奶茶。\"饱腹感很强，比奶茶健康多了。\"", "text"),
            ("【多场景回顾40-50s】囤货→开盖→搭配→带出门。\"小小一杯放包里很方便。\"", "text"),
            ("【总结50-58s】\"解馋管饱健康还便携，列入回购清单。\"", "text"),
            ("产品植入点", "heading2"),
            ("0-4s 日常零食开场 | 4-8s 无限回购 | 8-18s 质地+卖点 | 18-28s 三种口味 | 28-40s 办公场景 | 40-50s 便携", "text"),
            ("结尾 CTA（58-68s）", "heading2"),
            ("\"你们还有啥好吃的健康零食？评论区互相安利～\"", "text"),
            ("#轻醒轻食酸奶 #好物推荐 #减脂期零食 #办公室零食", "text"),
            ("合规提醒", "heading2"),
            ("无减肥/治疗/降糖功效承诺 | 无夸大宣传 | 无对比贬低 | 产品名称精确：轻醒轻食酸奶 | 注意：蛋白质含量数据需品牌方确认", "text"),
        ]
    }
}

# ============================================================
# 主流程
# ============================================================

def main():
    if not APP_ID or not APP_SECRET:
        print("[错误] 未配置 FEISHU_APP_ID 和 FEISHU_APP_SECRET，请检查 .env 文件")
        return

    # --- 选择达人 ---
    print("\n[选择脚本]")
    print("  1. 盐汽水阿姨（ASMR轻食风格）")
    print("  2. 柯爱林呀_（好物推荐风格）")
    choice = input("  请输入编号 (1/2): ").strip()
    if choice not in SCRIPTS:
        print("[错误] 无效选择")
        return
    script = SCRIPTS[choice]

    # --- 选择分享方式 ---
    print("\n[选择分享方式]")
    print("  1. 公开链接 — 生成分享链接，任何人可查看")
    print("  2. 邮箱分享 — 通过邮箱添加协作者（文档出现在对方云文档）")
    print("  3. 手机号分享 — 通过手机号查找并添加协作者")
    share_mode = input("  请输入编号 (1/2/3): ").strip()

    share_target = None
    if share_mode == "2":
        share_target = input("  请输入对方的飞书邮箱: ").strip()
        if not share_target or "@" not in share_target:
            print("[错误] 邮箱格式无效")
            return
    elif share_mode == "3":
        share_target = input("  请输入你的飞书绑定手机号: ").strip()
        if not share_target:
            print("[错误] 手机号不能为空")
            return

    # --- 开始写入 ---
    print("\n[开始写入飞书文档...]")

    try:
        token = get_tenant_access_token()
        print("  [OK] token 获取成功")
    except Exception as e:
        print(f"  [错误] {e}")
        return

    # 创建文档
    doc_id = create_document(token, script["title"])
    print(f"  [OK] 文档创建成功")

    # 写入内容
    print("  [写入内容...]")
    write_blocks(token, doc_id, script["blocks"])
    print("  [OK] 内容写入完成")

    # 分享
    if share_mode == "1":
        print("  [设置公开分享...]")
        if share_public_link(token, doc_id):
            print("  [OK] 公开链接已生成")
        else:
            print("  [!] 公开分享设置失败")

    elif share_mode == "2":
        print(f"  [添加协作者: {share_target}]")
        if share_with_email(token, doc_id, share_target):
            print(f"  [OK] 已添加 {share_target} 为协作者，文档将出现在对方的云文档中")
        else:
            print("  [改用公开链接作为备选...]")
            share_public_link(token, doc_id)

    elif share_mode == "3":
        print(f"  [通过手机号查找用户: {share_target}]")
        open_id = lookup_user_by_phone(token, share_target)
        if open_id:
            print(f"  [找到用户，正在分享...]")
            if share_with_openid(token, doc_id, open_id):
                print(f"  [OK] 文档已写入你的云文档！")
            else:
                print("  [改用公开链接作为备选...]")
                share_public_link(token, doc_id)
        else:
            print("  [!] 无法通过手机号查找到用户（需要 contact:contact:readonly 权限）")
            print("  [改用公开链接...]")
            share_public_link(token, doc_id)
            print("\n  [提示] 如果你想让文档出现在你的云文档中，可以：")
            print("   1. 在飞书开放平台给你的应用添加 contact:contact:readonly 权限并重新发布")
            print("   2. 或使用邮箱分享模式")
            print("   3. 或复制上面的链接，在浏览器打开后手动添加到云文档")

    # 输出结果
    print("\n" + "=" * 50)
    print("  [完成]")
    print(f"  链接: https://www.feishu.cn/docx/{doc_id}")
    if share_mode == "1":
        print("  任何人打开此链接即可查看")
    elif share_mode == "2":
        print(f"  已分享到 {share_target}，对方可在云文档中查看")
    elif share_mode == "3":
        print(f"  已通过手机号分享，请查看你的云文档")
    print("=" * 50)


if __name__ == "__main__":
    main()
