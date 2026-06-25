#!/bin/bash
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

echo "===== 1. 检查工具链 ====="
protoc --version
cmake --version | head -1

echo ""
echo "===== 2. 用 protoc 生成 C++ 代码 ====="
mkdir -p generated
protoc --cpp_out=generated proto/tutorial.proto
echo "生成文件:"
ls -la generated/tutorial.pb.*

echo ""
echo "===== 3. 查看生成的 .h 文件中的方法签名 ====="
echo "--- mutable_user / has_user / clear_user ---"
grep -n "mutable_user\|has_user\|void clear_user" generated/tutorial.pb.h | head -5

echo ""
echo "--- MergeFrom / CopyFrom ---"
grep -n "void MergeFrom\|void CopyFrom" generated/tutorial.pb.h | head -10

echo ""
echo "--- browsed_photo_ids 相关方法 ---"
grep -n "browsed_photo_ids" generated/tutorial.pb.h | head -10

echo ""
echo "===== 4. CMake 构建 ====="
mkdir -p build
cd build
cmake ..
make -j$(sysctl -n hw.ncpu)

echo ""
echo "===== 5. 运行 ====="
echo ""
./test_pb
