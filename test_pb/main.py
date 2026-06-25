"""
Protobuf 完整示例 —— 纯 Python 版
演示: 序列化、反序列化、MergeFrom、mutable、clear、反射

运行: source .venv/bin/activate && python main.py
"""
import sys
import os

# 确保能找到生成的 pb2 模块
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'generated'))

from tutorial_pb2 import UserInfo, BrowseSet, GetRequest, GetResponse
from google.protobuf import descriptor_pool, reflection


def build_request():
    """发送端：构造请求并序列化"""
    request = GetRequest()

    # 设置 user 信息
    request.user.uid = 12345
    request.user.name = "Ray"
    request.user.is_nebula_user = True
    request.user.browsed_photo_ids.append(1001)
    request.user.browsed_photo_ids.append(1002)

    # 设置 browse_set
    request.browse_set.browsed_ids.append(2001)
    request.browse_set.browsed_ids.append(2002)
    request.browse_set.browsed_ids.append(2003)

    # 设置分页
    request.page = 1

    # ===== 演示 MergeFrom =====
    # 将 browse_set 的 browsed_ids 合并到 user 的 browsed_photo_ids
    if request.HasField('browse_set'):
        request.user.browsed_photo_ids.extend(request.browse_set.browsed_ids)
        # extend 等价于 C++ 的 MergeFrom（对 repeated 字段而言）

    # 序列化为二进制
    serialized = request.SerializeToString()

    print("=" * 50)
    print("发送端")
    print("=" * 50)
    print(f"序列化后字节数: {len(serialized)}")
    print(f"原始请求:\n{request}")
    print()

    return serialized


def parse_request(serialized):
    """接收端：反序列化并读取字段"""
    request = GetRequest()
    request.ParseFromString(serialized)

    print("=" * 50)
    print("接收端")
    print("=" * 50)
    print("反序列化成功!\n")

    # ---- 逐字段读取 ----

    # 1. 检查并读取 user
    if request.HasField('user'):
        user = request.user
        print(f"user.uid:              {user.uid}")
        print(f"user.name:             {user.name}")
        print(f"user.is_nebula_user:   {user.is_nebula_user}")
        print(f"user.browsed_photo_ids: {list(user.browsed_photo_ids)}")
    else:
        print("user 字段未设置")

    # 2. 检查并读取 browse_set
    if request.HasField('browse_set'):
        bs = request.browse_set
        print(f"browse_set.browsed_ids: {list(bs.browsed_ids)}")

    # 3. 读取标量字段
    print(f"page:                  {request.page}")

    # ---- 演示 clear 和修改 ----
    print("\n----- 演示 clear / 修改 -----")

    # clear 单个字段
    request.user.ClearField('browsed_photo_ids')
    print(f"ClearField 后 browsed_photo_ids: {list(request.user.browsed_photo_ids)}")

    # 直接修改
    request.user.uid = 99999
    print(f"修改 uid 后: {request.user.uid}")

    # ---- 构造 Response 并序列化 ----
    print("\n" + "=" * 50)
    print("构造 Response")
    print("=" * 50)
    response = GetResponse()
    response.code = 0
    response.msg = "success"
    response.photo_urls.append("https://example.com/photo1.jpg")
    response.photo_urls.append("https://example.com/photo2.jpg")

    resp_serialized = response.SerializeToString()
    print(f"Response 字节数: {len(resp_serialized)}")
    print(f"Response:\n{response}")

    # ---- 解析 Response ----
    resp2 = GetResponse()
    resp2.ParseFromString(resp_serialized)
    print(f"解析 Response: code={resp2.code} msg={resp2.msg}")
    for i, url in enumerate(resp2.photo_urls):
        print(f"  photo[{i}]: {url}")


def print_field_info(msg):
    """反射：运行时查看字段信息"""
    print("\n" + "=" * 50)
    print("反射：运行时查看字段信息")
    print("=" * 50)

    desc = msg.DESCRIPTOR
    print(f"消息名: {desc.name}")
    print(f"完整名: {desc.full_name}")
    print(f"字段数: {len(desc.fields)}")

    # 类型编号到名称的映射
    TYPE_NAMES = {
        1: 'double', 2: 'float', 3: 'int64', 4: 'uint64', 5: 'int32',
        6: 'fixed64', 7: 'fixed32', 8: 'bool', 9: 'string', 10: 'group',
        11: 'message', 12: 'bytes', 13: 'uint32', 14: 'enum', 15: 'sfixed32',
        16: 'sfixed64', 17: 'sint32', 18: 'sint64',
    }

    for field in desc.fields:
        label = "repeated" if field.label == field.LABEL_REPEATED else "singular"
        type_name = TYPE_NAMES.get(field.type, str(field.type))
        print(f"  name={field.name:25s} number={field.number} "
              f"type={type_name:15s} label={label}")

        # 对 message 类型字段递归打印
        if field.message_type:
            for sub_field in field.message_type.fields:
                sub_label = "repeated" if sub_field.label == sub_field.LABEL_REPEATED else "singular"
                sub_type_name = TYPE_NAMES.get(sub_field.type, str(sub_field.type))
                print(f"    ├── name={sub_field.name:20s} number={sub_field.number} "
                      f"type={sub_type_name:15s} label={sub_label}")


def demo_mergefrom_vs_copyfrom():
    """演示 MergeFrom vs CopyFrom 的区别"""
    print("\n" + "=" * 50)
    print("MergeFrom vs CopyFrom 区别")
    print("=" * 50)

    # 构造两个 UserInfo
    a = UserInfo()
    a.uid = 1
    a.name = "Alice"
    a.browsed_photo_ids.extend([100, 200])

    b = UserInfo()
    b.uid = 2
    b.name = "Bob"
    b.browsed_photo_ids.extend([300, 400])

    # CopyFrom: 完全替换
    c = UserInfo()
    c.uid = 9
    c.name = "Charlie"
    c.browsed_photo_ids.extend([500])
    c.CopyFrom(b)
    print(f"CopyFrom 后: uid={c.uid}, name={c.name}, ids={list(c.browsed_photo_ids)}")
    # uid=2, name=Bob, ids=[300, 400]  ← 完全被 b 替换

    # MergeFrom: repeated 追加，singular 覆盖
    d = UserInfo()
    d.uid = 9
    d.name = "Charlie"
    d.browsed_photo_ids.extend([500])
    d.MergeFrom(b)
    print(f"MergeFrom 后: uid={d.uid}, name={d.name}, ids={list(d.browsed_photo_ids)}")
    # uid=2, name=Bob, ids=[500, 300, 400]  ← repeated 追加! singular 覆盖!


def demo_serialize_formats():
    """演示不同序列化格式"""
    print("\n" + "=" * 50)
    print("不同序列化格式")
    print("=" * 50)

    req = GetRequest()
    req.user.uid = 42
    req.user.name = "test"
    req.page = 3

    # 二进制（最紧凑）
    binary = req.SerializeToString()
    print(f"二进制: {len(binary)} 字节 → {binary.hex()}")

    # 文本格式（人类可读）
    from google.protobuf import text_format
    text = text_format.MessageToString(req)
    print(f"文本格式:\n{text}")

    # JSON 格式
    from google.protobuf import json_format
    json_str = json_format.MessageToJson(req)
    print(f"JSON 格式:\n{json_str}")


if __name__ == '__main__':
    # 1. 发送端：构造 + 序列化
    serialized = build_request()

    # 2. 模拟网络传输
    print("=" * 50)
    print(f"模拟网络传输: {len(serialized)} 字节...")
    print("=" * 50)
    print()

    # 3. 接收端：反序列化 + 读取
    parse_request(serialized)

    # 4. 反射演示
    req = GetRequest()
    req.ParseFromString(serialized)
    print_field_info(req)

    # 5. MergeFrom vs CopyFrom
    demo_mergefrom_vs_copyfrom()

    # 6. 序列化格式对比
    demo_serialize_formats()
