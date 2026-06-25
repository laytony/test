#!/bin/bash
# fix_ssh_config.sh

echo "=== 修复 SSH 配置 ==="

# 备份现有配置
if [ -f ~/.ssh/config ]; then
    cp ~/.ssh/config ~/.ssh/config.backup.$(date +%s)
    echo "已备份旧配置到 ~/.ssh/config.backup"
fi

# 创建新的配置
cat > ~/.ssh/config << 'EOF'
# GitHub 配置
Host github.com
    HostName github.com
    User git
    IdentityFile ~/.ssh/id_personal_rsa
    IdentitiesOnly yes
EOF

# 设置权限
chmod 600 ~/.ssh/config

# 重启 SSH 代理
killall ssh-agent 2>/dev/null || true
eval "$(ssh-agent -s)"
ssh-add ~/.ssh/id_personal_rsa

echo -e "\n=== 测试连接 ==="
ssh -T git@github.com

echo -e "\n✅ 配置完成！现在可以使用 git 命令了。"
