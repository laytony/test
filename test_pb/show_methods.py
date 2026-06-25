"""
查看 protoc 生成的 Python 代码
展示 MergeFrom、ParseFromString、SerializeToString 等方法来自哪里
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'generated'))

from tutorial_pb2 import GetRequest, UserInfo, BrowseSet

def show_method_origin(obj, method_name):
    """追踪方法来自哪个类"""
    for cls in type(obj).__mro__:
        if method_name in cls.__dict__:
            print(f"  {method_name:30s} ← 定义在 {cls.__module__}.{cls.__name__}")
            return
    print(f"  {method_name:30s} ← 未找到定义")

print("=" * 60)
print("Protobuf 生成类的方法继承链")
print("=" * 60)

print("\n--- UserInfo 继承链 ---")
for cls in type(UserInfo()).__mro__:
    print(f"  {cls.__module__:40s} {cls.__name__}")

print("\n--- 关键方法的定义位置 ---")
obj = GetRequest()
for method in ['SerializeToString', 'ParseFromString', 'MergeFrom', 'CopyFrom',
               'ClearField', 'HasField', 'Clear', 'ByteSize', 'IsInitialized',
               'SerializeToArray', 'ParseFromArray', 'ListFields']:
    show_method_origin(obj, method)

print("\n--- Python vs C++ 方法对照 ---")
print("""
  Python                          C++ 等价
  ─────────────────────────────── ──────────────────────────────
  msg.user                        msg.user()                     (const getter)
  msg.user.uid = 42               msg.mutable_user()->set_uid(42) (mutable + setter)
  msg.HasField('user')            msg.has_user()
  msg.ClearField('user')          msg.clear_user()
  msg.browsed_ids.append(x)       msg.add_browsed_ids(x)
  msg.browsed_ids.extend(lst)     msg.mutable_browsed_ids()->MergeFrom(...)
  msg.MergeFrom(other)            msg.MergeFrom(other)
  msg.CopyFrom(other)             msg.CopyFrom(other)
  msg.SerializeToString(s)        msg.SerializeToString(s)
  msg.ParseFromString(s)          msg.ParseFromArray(data, size)
  len(msg.browsed_ids)            msg.browsed_ids_size()
  msg.browsed_ids[i]              msg.browsed_ids(i)
""")

print("--- 生成的 Python 文件内容 ---")
pb2_path = os.path.join(os.path.dirname(__file__), 'generated', 'tutorial_pb2.py')
with open(pb2_path, 'r') as f:
    content = f.read()
    print(f"文件: {pb2_path}")
    print(f"大小: {len(content)} 字节")
    print(f"行数: {len(content.splitlines())}")
    print()
    # 显示文件内容（较短）
    print(content)
