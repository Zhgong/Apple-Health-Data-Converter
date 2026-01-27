# Quick Publishing Guide

快速发布到 PyPI 的步骤总结。完整指南见 [PUBLISHING_TO_PYPI.md](PUBLISHING_TO_PYPI.md)。

## 首次发布前准备（只需做一次）

### 1. 创建 PyPI 账号
- 注册：https://pypi.org/account/register/
- 验证邮箱
- 启用 2FA（推荐）

### 2. 创建 API Token
1. 访问：https://pypi.org/manage/account/token/
2. 创建新 token，命名如 "apple-health-converter"
3. 保存 token（格式：`pypi-...`）

### 3. 安装发布工具
```bash
pip install --upgrade build twine
```

### 4. 更新 pyproject.toml
编辑以下字段：
```toml
authors = [{name = "你的名字", email = "你的邮箱@example.com"}]

[project.urls]
Homepage = "https://github.com/你的用户名/apple-health-converter"
Repository = "https://github.com/你的用户名/apple-health-converter"
```

## 每次发布步骤

### 1. 准备发布
```bash
# 确保所有测试通过
pytest

# 更新版本号（在 pyproject.toml 中）
version = "0.3.2"  # 递增版本号

# 提交更改
git add pyproject.toml
git commit -m "Bump version to 0.3.2"
git tag -a v0.3.2 -m "Release v0.3.2"
git push origin master
git push origin v0.3.2
```

### 2. 构建包
```bash
# 清理旧构建
rm -rf dist/ build/ *.egg-info/

# 构建
python -m build
```

### 3. 上传到 PyPI
```bash
# 上传
twine upload dist/*

# 输入凭据：
# username: __token__
# password: pypi-你的token
```

### 4. 验证
```bash
# 测试安装
pip install --upgrade apple-health-converter
apple-health-converter --help
```

## 一键发布脚本

创建文件 `scripts/publish.sh`：

```bash
#!/bin/bash
set -e

# 颜色输出
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}=== Apple Health Converter Publishing Script ===${NC}"

# 1. 检查工作区是否干净
if [[ -n $(git status -s) ]]; then
    echo -e "${RED}Error: Working directory is not clean. Commit your changes first.${NC}"
    exit 1
fi

# 2. 运行测试
echo -e "${BLUE}Running tests...${NC}"
pytest || { echo -e "${RED}Tests failed!${NC}"; exit 1; }

# 3. 获取当前版本
VERSION=$(grep -Po '(?<=version = ")[^"]*' pyproject.toml)
echo -e "${BLUE}Current version: ${VERSION}${NC}"

# 4. 清理旧构建
echo -e "${BLUE}Cleaning old builds...${NC}"
rm -rf dist/ build/ *.egg-info/

# 5. 构建包
echo -e "${BLUE}Building package...${NC}"
python -m build

# 6. 检查包
echo -e "${BLUE}Checking package...${NC}"
twine check dist/*

# 7. 询问是否上传
read -p "Upload to PyPI? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo -e "${BLUE}Uploading to PyPI...${NC}"
    twine upload dist/*
    echo -e "${GREEN}✓ Published successfully!${NC}"
    echo -e "${GREEN}Users can now install with: pip install apple-health-converter${NC}"
else
    echo -e "${BLUE}Upload cancelled.${NC}"
    echo -e "${BLUE}To upload manually: twine upload dist/*${NC}"
fi
```

使用方法：
```bash
chmod +x scripts/publish.sh
./scripts/publish.sh
```

## 使用 TestPyPI 先测试（推荐）

首次发布前，建议先在 TestPyPI 测试：

```bash
# 1. 注册 TestPyPI 账号
# https://test.pypi.org/account/register/

# 2. 创建 TestPyPI token
# https://test.pypi.org/manage/account/token/

# 3. 上传到 TestPyPI
twine upload --repository testpypi dist/*

# 4. 测试安装
pip install --index-url https://test.pypi.org/simple/ \
    --extra-index-url https://pypi.org/simple/ \
    apple-health-converter

# 5. 验证无误后，再上传到正式 PyPI
twine upload dist/*
```

## 版本号规则

遵循语义化版本：`MAJOR.MINOR.PATCH`

- **PATCH** (0.3.2): 错误修复，向后兼容
- **MINOR** (0.4.0): 新功能，向后兼容
- **MAJOR** (1.0.0): 破坏性更改

示例：
- 修复 bug: `0.3.1` → `0.3.2`
- 添加新功能: `0.3.1` → `0.4.0`
- 破坏性更改: `0.3.1` → `1.0.0`

## 常见问题

**Q: 如何更新已发布的包？**
A: 增加版本号，重新构建并上传。不能覆盖已存在的版本。

**Q: 上传失败 "File already exists"？**
A: 版本号已存在，需要递增版本号。

**Q: 忘记 API token？**
A: 重新创建一个新的 token。

**Q: 如何撤回已发布的版本？**
A: 无法删除，但可以标记为 "yanked"（不推荐安装）。

## 完整工作流示例

```bash
# 1. 开发新功能
# ... coding ...

# 2. 测试
pytest
mypy .

# 3. 更新版本
vim pyproject.toml  # version = "0.4.0"

# 4. 提交并标记
git add .
git commit -m "Add new feature XYZ"
git tag -a v0.4.0 -m "Release v0.4.0: Add feature XYZ"
git push origin master
git push origin v0.4.0

# 5. 构建和发布
rm -rf dist/
python -m build
twine upload dist/*

# 6. 验证
pip install --upgrade apple-health-converter
```

## 下一步

发布成功后：
1. ✅ 在 GitHub 创建 Release
2. ✅ 更新 README 徽章（可选）
3. ✅ 宣布发布（社交媒体、论坛等）

---

**需要帮助？** 查看 [完整发布指南](PUBLISHING_TO_PYPI.md)
