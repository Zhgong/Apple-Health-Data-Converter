# PyPI Publishing Setup Complete

✅ **项目已配置完成，可以发布到 PyPI！**

## 已完成的配置

### 1. **pyproject.toml 配置** ✅
- [x] 版本更新到 0.3.1
- [x] README 格式配置为 Markdown
- [x] 包元数据完整
- [x] 依赖项正确定义
- [x] 开发依赖分离
- [x] 入口点配置（命令行工具）

### 2. **MANIFEST.in** ✅
- [x] 包含所有必要文件
- [x] README.md、LICENSE
- [x] 文档目录（docs/）
- [x] 示例脚本（examples/）
- [x] 排除测试和构建文件

### 3. **.gitignore** ✅
- [x] 排除构建产物（dist/, build/, *.egg-info/）
- [x] 排除测试缓存
- [x] 排除覆盖率文件

### 4. **发布文档** ✅
- [x] 完整发布指南：`docs/PUBLISHING_TO_PYPI.md`
- [x] 快速发布指南：`docs/QUICK_PUBLISH.md`
- [x] 自动化脚本：`scripts/publish.sh`

## 下一步：首次发布

### 在发布前，需要完成以下操作：

#### 1. 更新个人信息
编辑 `pyproject.toml`：
```toml
authors = [
    {name = "你的名字", email = "你的邮箱@example.com"}
]

[project.urls]
Homepage = "https://github.com/你的用户名/apple-health-converter"
Repository = "https://github.com/你的用户名/apple-health-converter"
Issues = "https://github.com/你的用户名/apple-health-converter/issues"
```

#### 2. 创建 PyPI 账号
- **生产环境**: https://pypi.org/account/register/
- **测试环境**: https://test.pypi.org/account/register/

#### 3. 创建 API Token
1. 访问：https://pypi.org/manage/account/token/
2. 创建新 token（命名如：apple-health-converter）
3. 保存 token（格式：`pypi-AgE...`）

#### 4. 安装发布工具
```bash
pip install --upgrade build twine
```

## 快速发布（推荐使用脚本）

```bash
# 使用自动化脚本
./scripts/publish.sh
```

脚本会：
1. ✅ 检查 git 状态
2. ✅ 运行所有测试
3. ✅ 清理旧构建
4. ✅ 构建新包
5. ✅ 验证包完整性
6. ✅ 询问上传目标（TestPyPI 或 PyPI）
7. ✅ 上传包

## 手动发布步骤

如果你想手动控制每一步：

```bash
# 1. 更新版本号（在 pyproject.toml 中）
version = "0.3.1"

# 2. 提交并打标签
git add pyproject.toml
git commit -m "Bump version to 0.3.1"
git tag -a v0.3.1 -m "Release v0.3.1"
git push origin master
git push origin v0.3.1

# 3. 清理并构建
rm -rf dist/ build/ *.egg-info/
python -m build

# 4. 检查包
twine check dist/*

# 5. 先上传到 TestPyPI（推荐）
twine upload --repository testpypi dist/*

# 6. 测试安装
pip install --index-url https://test.pypi.org/simple/ \
    --extra-index-url https://pypi.org/simple/ \
    apple-health-converter

# 7. 确认无误后，上传到正式 PyPI
twine upload dist/*
```

## 验证发布

发布成功后，用户可以这样安装：

```bash
# 从 PyPI 安装（发布后）
pip install apple-health-converter

# 使用命令行工具
apple-health-converter --help

# 或作为模块使用
python -m main export.xml
```

## 包含的文件

发布到 PyPI 的包会包含：

```
apple-health-converter-0.3.1/
├── README.md                    # 项目说明
├── LICENSE                      # MIT 许可证
├── requirements.txt             # 生产依赖
├── requirements-dev.txt         # 开发依赖
├── config.py                    # 配置文件
├── main.py                      # 主入口点
├── parsers/                     # 解析器模块
│   ├── __init__.py
│   ├── record_parser.py
│   ├── workout_parser.py
│   ├── activity_parser.py
│   └── xml_parser.py
├── writers/                     # 写入器模块
│   ├── __init__.py
│   ├── csv_writer.py
│   ├── json_writer.py
│   └── summary_writer.py
├── processors/                  # 处理器模块
│   ├── __init__.py
│   ├── aggregator.py
│   └── timezone_handler.py
├── utils/                       # 工具模块
│   ├── __init__.py
│   ├── validation.py
│   └── progress_tracker.py
├── examples/                    # 示例脚本
│   ├── analyze_heart_rate.py
│   ├── analyze_workouts.py
│   ├── analyze_activities.py
│   ├── quick_stats.py
│   ├── list_metrics.py
│   └── view_aggregates.py
└── docs/                        # 文档
    ├── README.zh-CN.md
    ├── PUBLISHING_TO_PYPI.md
    ├── QUICK_PUBLISH.md
    └── PYPI_SETUP_COMPLETE.md
```

## 版本管理

遵循语义化版本规则：

- **0.3.2** - 修复 bug（PATCH）
- **0.4.0** - 新功能（MINOR）
- **1.0.0** - 重大更新（MAJOR）

每次发布：
1. 更新 `pyproject.toml` 中的版本号
2. 创建 git tag: `git tag -a v0.3.2 -m "Release message"`
3. 运行发布脚本或手动发布

## 发布后的工作

✅ **在 GitHub 创建 Release**
1. 访问仓库的 Releases 页面
2. 点击 "Draft a new release"
3. 选择刚创建的 tag（v0.3.1）
4. 填写发布说明
5. 可以附加 `dist/` 中的文件

✅ **添加 PyPI 徽章到 README**（可选）
```markdown
[![PyPI version](https://badge.fury.io/py/apple-health-converter.svg)](https://badge.fury.io/py/apple-health-converter)
[![Python versions](https://img.shields.io/pypi/pyversions/apple-health-converter.svg)](https://pypi.org/project/apple-health-converter/)
[![Downloads](https://pepy.tech/badge/apple-health-converter)](https://pepy.tech/project/apple-health-converter)
```

## 故障排除

### "File already exists"
- 原因：该版本号已发布
- 解决：递增版本号

### "Invalid authentication"
- 原因：Token 错误
- 解决：检查用户名是 `__token__`，密码是完整的 token

### "Package name taken"
- 原因：包名已被使用
- 解决：在 `pyproject.toml` 中更改包名

### README 不显示
- 原因：Markdown 格式问题
- 解决：使用 `python -m readme_renderer README.md` 测试

## 有用的命令

```bash
# 检查包的内容
tar -tzf dist/apple-health-converter-0.3.1.tar.gz
unzip -l dist/apple_health_converter-0.3.1-py3-none-any.whl

# 测试 README 渲染
pip install readme-renderer[md]
python -m readme_renderer README.md

# 查看包的元数据
pip show apple-health-converter

# 列出包含的文件
pip show -f apple-health-converter
```

## 资源链接

- 📦 [PyPI 官方指南](https://packaging.python.org/tutorials/packaging-projects/)
- 📚 [Twine 文档](https://twine.readthedocs.io/)
- 🔧 [Setuptools 文档](https://setuptools.pypa.io/)
- 📖 [Python 打包用户指南](https://packaging.python.org/)

## 检查清单

在发布前确认：

- [ ] 更新了 `pyproject.toml` 中的作者信息和邮箱
- [ ] 更新了 GitHub 仓库 URLs
- [ ] 版本号已递增
- [ ] 所有测试通过（`pytest`）
- [ ] 类型检查通过（`mypy .`）
- [ ] README.md 完整且格式正确
- [ ] LICENSE 文件存在
- [ ] Git 工作区干净
- [ ] 已创建 PyPI 账号和 API token
- [ ] 安装了 build 和 twine

完成上述步骤后，运行：
```bash
./scripts/publish.sh
```

祝发布顺利！🚀
