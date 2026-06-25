#include <iostream>
#include <string>
#include "tutorial.pb.h"

using namespace tutorial;

// ========== 发送端：构造请求并序列化 ==========
std::string build_request() {
    GetRequest request;

    // 设置 user 信息
    auto* user = request.mutable_user();
    user->set_uid(12345);
    user->set_name("Ray");
    user->set_is_nebula_user(true);
    user->add_browsed_photo_ids(1001);
    user->add_browsed_photo_ids(1002);

    // 设置 browse_set
    auto* browse_set = request.mutable_browse_set();
    browse_set->add_browsed_ids(2001);
    browse_set->add_browsed_ids(2002);
    browse_set->add_browsed_ids(2003);

    // 设置分页
    request.set_page(1);

    // ===== 演示 MergeFrom =====
    // 将 browse_set 的 browsed_ids 合并到 user 的 browsed_photo_ids
    if (request.has_browse_set()) {
        request.mutable_user()->mutable_browsed_photo_ids()->MergeFrom(
            request.browse_set().browsed_ids());
    }

    // 序列化为二进制字符串
    std::string serialized;
    bool ok = request.SerializeToString(&serialized);
    if (!ok) {
        std::cerr << "序列化失败!" << std::endl;
        return "";
    }

    std::cout << "===== 发送端 =====" << std::endl;
    std::cout << "序列化后字节数: " << serialized.size() << std::endl;
    std::cout << "原始请求:\n" << request.DebugString() << std::endl;

    return serialized;
}

// ========== 接收端：反序列化并读取字段 ==========
void parse_request(const std::string& serialized) {
    GetRequest request;

    // 从二进制字符串反序列化
    bool ok = request.ParseFromString(serialized);
    if (!ok) {
        std::cerr << "反序列化失败!" << std::endl;
        return;
    }

    std::cout << "===== 接收端 =====" << std::endl;
    std::cout << "反序列化成功!\n" << std::endl;

    // ---- 逐字段读取 ----

    // 1. 检查并读取 user
    if (request.has_user()) {
        const auto& user = request.user();
        std::cout << "user.uid:              " << user.uid() << std::endl;
        std::cout << "user.name:             " << user.name() << std::endl;
        std::cout << "user.is_nebula_user:   " << (user.is_nebula_user() ? "true" : "false") << std::endl;

        // 读取 repeated 字段
        std::cout << "user.browsed_photo_ids: ";
        for (int i = 0; i < user.browsed_photo_ids_size(); i++) {
            std::cout << user.browsed_photo_ids(i);
            if (i < user.browsed_photo_ids_size() - 1) std::cout << ", ";
        }
        std::cout << std::endl;
    } else {
        std::cout << "user 字段未设置" << std::endl;
    }

    // 2. 检查并读取 browse_set
    if (request.has_browse_set()) {
        const auto& bs = request.browse_set();
        std::cout << "browse_set.browsed_ids: ";
        for (auto id : bs.browsed_ids()) {
            std::cout << id << " ";
        }
        std::cout << std::endl;
    }

    // 3. 读取标量字段
    std::cout << "page:                  " << request.page() << std::endl;

    // ---- 演示 clear 和 mutable ----
    std::cout << "\n----- 演示 clear/mutable -----" << std::endl;

    // clear 单个字段
    request.mutable_user()->clear_browsed_photo_ids();
    std::cout << "clear_browsed_photo_ids 后 size: "
              << request.user().browsed_photo_ids_size() << std::endl;

    // mutable 获取指针修改
    auto* user = request.mutable_user();
    user->set_uid(99999);
    std::cout << "mutable_user()->set_uid(99999) 后: " << request.user().uid() << std::endl;

    // ---- 构造 Response 并序列化 ----
    std::cout << "\n===== 构造 Response =====" << std::endl;
    GetResponse response;
    response.set_code(0);
    response.set_msg("success");
    response.add_photo_urls("https://example.com/photo1.jpg");
    response.add_photo_urls("https://example.com/photo2.jpg");

    std::string resp_serialized;
    response.SerializeToString(&resp_serialized);
    std::cout << "Response 字节数: " << resp_serialized.size() << std::endl;
    std::cout << response.DebugString() << std::endl;

    // ---- 解析 Response ----
    GetResponse resp2;
    resp2.ParseFromString(resp_serialized);
    std::cout << "解析 Response: code=" << resp2.code()
              << " msg=" << resp2.msg() << std::endl;
    for (int i = 0; i < resp2.photo_urls_size(); i++) {
        std::cout << "  photo[" << i << "]: " << resp2.photo_urls(i) << std::endl;
    }
}

// ========== 反射：运行时查看字段信息 ==========
void print_field_info(const google::protobuf::Message& msg) {
    std::cout << "\n===== 反射：运行时查看字段信息 =====" << std::endl;
    const auto* desc = msg.GetDescriptor();
    const auto* refl = msg.GetReflection();

    std::cout << "消息名: " << desc->name() << std::endl;
    std::cout << "字段数: " << desc->field_count() << std::endl;

    for (int i = 0; i < desc->field_count(); i++) {
        const auto* field = desc->field(i);
        std::cout << "  [" << i << "] name=" << field->name()
                  << " number=" << field->number()
                  << " type=" << field->type_name()
                  << " label=" << (field->is_repeated() ? "repeated" : "singular");

        // 检查字段是否已设值
        if (!field->is_repeated()) {
            if (field->type() == google::protobuf::FieldDescriptor::TYPE_MESSAGE) {
                std::cout << " has=" << refl->HasField(msg, field);
            }
        }
        std::cout << std::endl;
    }
}

int main() {
    // 验证 protobuf 库版本
    GOOGLE_PROTOBUF_VERIFY_VERSION;

    // 1. 发送端：构造 + 序列化
    std::string serialized = build_request();
    if (serialized.empty()) return 1;

    // 2. 模拟网络传输（实际就是这段 binary string）
    std::cout << "===== 模拟网络传输 =====" << std::endl;
    std::cout << "传输 " << serialized.size() << " 字节...\n" << std::endl;

    // 3. 接收端：反序列化 + 读取
    parse_request(serialized);

    // 4. 反射演示
    GetRequest req;
    req.ParseFromString(serialized);
    print_field_info(req);

    // 清理 protobuf 全局资源
    google::protobuf::ShutdownProtobufLibrary();
    return 0;
}
