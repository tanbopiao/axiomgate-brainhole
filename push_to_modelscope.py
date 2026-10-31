#!/usr/bin/env python3
"""推送 AxiomGate 作品到魔搭数据湖（新建独立作品数据集）
用法: python3 push_to_modelscope.py <ACCESS_TOKEN> [数据集名]
示例: python3 push_to_modelscope.py ms-xxxxx axiomgate-brainhole
"""
import os
import sys

from modelscope.hub.api import HubApi

TOKEN = os.environ.get("MS_TOKEN") or (sys.argv[1] if len(sys.argv) > 1 else "")
DATASET_NAME = sys.argv[2] if len(sys.argv) > 2 else "axiomgate-brainhole"

if not TOKEN:
    sys.exit("用法: python3 push_to_modelscope.py <ACCESS_TOKEN> [数据集名]")

api = HubApi()
api.login(TOKEN)
user = api.whoami()
namespace = user.username if hasattr(user, "username") else str(user)
print(f"已登录: {namespace}")

repo_url = api.create_dataset(
    dataset_name=DATASET_NAME,
    namespace=namespace,
    chinese_name="脑洞营业中·元极恒一 AxiomGate",
    license="Apache License 2.0",
    visibility=1,  # 1 = 公开（评委可通过链接访问）
    description="2026 青年 AI 黑客松作品：一次决策入口贯穿全部请求——SOP × RedTeam × 审批闭环。SC-01~09 全过，红队 9/9 拦截，评分 92。",
)
print("数据集已创建:", repo_url)

# 上传整个作品包
import os
folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "push_staging")
print("上传文件包 ...", flush=True)
api.upload_folder(repo_id=f"{namespace}/{DATASET_NAME}", folder_path=folder)
print("上传完成")

detail = api.get_dataset_detail(f"{namespace}/{DATASET_NAME}")
print("\n===== 数据集详情 =====")
print("名称:", detail.get("Name"))
print("可见性:", detail.get("Visibility"))
print("链接: https://www.modelscope.cn/datasets/%s/%s" % (namespace, DATASET_NAME))
