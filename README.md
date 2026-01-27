# Apple Health Data Converter

将 Apple Health 导出的 Export.xml 文件转换为结构化的 CSV 和 JSON 格式，包含原始数据和聚合摘要（每日/每周/每月）。

Convert Apple Health Export.xml files into organized CSV and JSON formats with both raw data and aggregated summaries (daily/weekly/monthly).

## 功能特性 Features

- **内存高效的流式处理**: 处理大型 XML 文件（2GB+）无需完全加载到内存
- **结构化输出**: 每种指标一个 CSV 文件，便于分析
- **全面的数据类型支持**: Records（健康记录）、Workouts（运动）、ActivitySummaries（活动摘要）
- **多级聚合**: 自动生成每日、每周、每月的统计摘要
- **进度追踪**: 实时进度条和内存监控
- **批量写入**: 高效的磁盘 I/O，可配置批次大小
- **详细统计**: 转换摘要和元数据
- **分析脚本**: 内置多个数据分析示例脚本

---

- **Memory-efficient streaming**: Process large XML files (2GB+) without loading into memory
- **Organized output**: One CSV file per metric type for easy analysis
- **Complete data type support**: Records, Workouts, ActivitySummaries
- **Multi-level aggregation**: Automatic daily, weekly, monthly summaries
- **Progress tracking**: Real-time progress bars with memory monitoring
- **Batched writing**: Efficient disk I/O with configurable batch sizes
- **Comprehensive stats**: Detailed conversion summary and metadata
- **Analysis scripts**: Built-in example scripts for data analysis

## 快速开始 Quick Start

### 安装 Installation

**方法 1: 从 GitHub 安装（推荐）**
```bash
pip install git+https://github.com/YOUR_GITHUB_USERNAME/apple-health-converter.git
```

**方法 2: 从源代码安装**
```bash
git clone https://github.com/YOUR_GITHUB_USERNAME/apple-health-converter.git
cd apple-health-converter
pip install .
```

**方法 3: 开发模式（用于贡献代码）**
```bash
git clone https://github.com/YOUR_GITHUB_USERNAME/apple-health-converter.git
cd apple-health-converter
pip install -e .
```

---

**Method 1: Install from GitHub (Recommended)**
```bash
pip install git+https://github.com/YOUR_GITHUB_USERNAME/apple-health-converter.git
```

**Method 2: Install from Source**
```bash
git clone https://github.com/YOUR_GITHUB_USERNAME/apple-health-converter.git
cd apple-health-converter
pip install .
```

**Method 3: Development Mode (for contributors)**
```bash
git clone https://github.com/YOUR_GITHUB_USERNAME/apple-health-converter.git
cd apple-health-converter
pip install -e .
```

### 基本使用 Basic Usage

安装后，可以使用命令行工具：
After installation, use the command-line tool:

```bash
# 转换数据 / Convert data
apple-health-converter export.xml --output converted_data

# 或直接运行模块 / Or run as module
python -m main export.xml --output converted_data
```

如果未安装包，也可以直接运行脚本：
If you haven't installed the package, you can run the script directly:

```bash
# 1. 转换 XML 数据（默认查找当前目录的 export.xml）
python main.py

# 2. 指定输入文件和输出目录
python main.py /path/to/export.xml --output my_converted_data

# 3. 运行数据聚合（生成每日/每周/每月摘要）
python processors/aggregator.py

# 可以指定输入输出目录
python processors/aggregator.py converted_data/raw/csv/records converted_data/aggregated
```

### 数据分析示例 Analysis Examples

```bash
# 查看所有可用的健康指标
python examples/list_metrics.py

# 查看任意指标的快速统计
python examples/quick_stats.py heart_rate

# 详细心率分析
python examples/analyze_heart_rate.py

# 运动数据分析
python examples/analyze_workouts.py

# 活动圆环分析
python examples/analyze_activities.py

# 查看聚合数据
python examples/view_aggregates.py heart_rate          # 查看所有级别
python examples/view_aggregates.py step_count daily    # 仅查看每日数据
python examples/view_aggregates.py heart_rate monthly  # 仅查看每月数据
```

## 输出结构 Output Structure

```
converted_data/
├── raw/                          # 原始数据导出
│   └── csv/
│       ├── records/              # 健康记录（每种指标一个文件）
│       │   ├── heart_rate.csv
│       │   ├── step_count.csv
│       │   ├── active_energy_burned.csv
│       │   ├── distance_walking_running.csv
│       │   ├── flights_climbed.csv
│       │   └── ... (43 个指标文件)
│       ├── workouts.csv          # 运动数据
│       └── activity_summaries.csv # 活动摘要
├── aggregated/                   # 聚合摘要
│   ├── daily/                    # 每日统计
│   │   └── csv/
│   │       ├── heart_rate_daily.csv
│   │       ├── step_count_daily.csv
│   │       └── ... (13 个指标)
│   ├── weekly/                   # 每周统计
│   │   └── csv/
│   │       ├── heart_rate_weekly.csv
│   │       └── ...
│   └── monthly/                  # 每月统计
│       └── csv/
│           ├── heart_rate_monthly.csv
│           └── ...
└── metadata/
    └── conversion_summary.json   # 转换摘要和元数据
```

## 数据格式 Data Format

### 原始记录 CSV (例: heart_rate.csv)

```csv
type,source_name,unit,value,creation_date,start_date,end_date,device,source_version
HKQuantityTypeIdentifierHeartRate,Apple Watch,count/min,72,2019-01-12 17:10:44,2019-01-12 17:10:44,2019-01-12 17:10:44,Apple Watch Series 4,5.1.2
```

### 每日聚合 CSV (例: heart_rate_daily.csv)

```csv
date,total,average,min,max,count,first_recorded,last_recorded
2019-01-12,10543.2,76.5,58,145,138,2019-01-12 06:23:15,2019-01-12 23:45:32
```

每个聚合文件包含以下统计信息：
- **total**: 总和
- **average**: 平均值
- **min**: 最小值
- **max**: 最大值
- **count**: 数据点数量
- **first_recorded** / **last_recorded**: 首次和末次记录时间

### 运动数据 CSV (workouts.csv)

```csv
workout_activity_type,duration,duration_unit,total_distance,total_distance_unit,total_energy_burned,total_energy_burned_unit,source_name,start_date,end_date
HKWorkoutActivityTypeCycling,35.27,min,12.5,km,342.958,kcal,Apple Watch,2019-01-12 17:10:44,2019-01-12 17:46:03
```

### 活动摘要 CSV (activity_summaries.csv)

```csv
date_components,active_energy_burned,active_energy_burned_goal,active_energy_burned_unit,apple_exercise_time,apple_exercise_time_goal,apple_stand_hours,apple_stand_hours_goal
2019-01-12,542.5,600,kcal,45,30,12,12
```

## 性能指标 Performance

基于实际测试（2.2 GB XML 文件，5,018,500 条记录）：

- **处理速度**: 4,000-5,000 条记录/秒
- **内存使用**: < 1.1 GB 峰值
- **处理时间**: 约 20-25 分钟（完整转换）
- **聚合时间**: 约 2-3 分钟（13 个指标）

## 实现状态 Implementation Status

### ✅ Phase 1 (MVP) - 已完成
- ✓ Record 元素的流式 XML 解析器
- ✓ 批量写入的 CSV 写入器
- ✓ 内存监控的进度追踪
- ✓ 按指标类型组织的文件结构

### ✅ Phase 2 - 已完成
- ✓ Workout 解析器（支持嵌套统计）
- ✓ ActivitySummary 解析器
- ✓ 多数据类型集成

### ✅ Phase 3 - 已完成
- ✓ 每日聚合
- ✓ 每周/每月聚合
- ✓ 时区处理
- ✓ 13 个数值指标的自动聚合

### Phase 4 - 进行中
- ✓ 文档完善
- [ ] 数据可视化
- [ ] ECG 文件处理
- [ ] GPX 路线解析
- [ ] SQLite 数据库导出

## 配置选项 Configuration

编辑 `config.py` 自定义设置：

```python
BATCH_SIZE = 50000          # 每批次记录数
OUTPUT_DIR = 'converted_data'
CSV_DELIMITER = ','
MAX_MEMORY_MB = 500
```

## 支持的健康指标 Supported Metrics

项目自动处理以下数值指标的聚合：

- `heart_rate` - 心率
- `step_count` - 步数
- `active_energy_burned` - 活动能量
- `basal_energy_burned` - 基础能量
- `distance_walking_running` - 步行跑步距离
- `flights_climbed` - 爬楼层数
- `respiratory_rate` - 呼吸频率
- `walking_speed` - 步行速度
- `walking_step_length` - 步长
- `apple_exercise_time` - 锻炼时间
- `apple_stand_time` - 站立时间
- `resting_heart_rate` - 静息心率
- `heart_rate_variability_s_d_n_n` - 心率变异性

## 故障排除 Troubleshooting

**文件未找到错误:**
- 确保 export.xml 在当前目录或提供完整路径
- 检查文件权限

**内存问题:**
- 减少 config.py 中的 BATCH_SIZE
- 关闭其他应用程序释放内存

**处理速度慢:**
- 检查磁盘速度（推荐使用 SSD 以获得最佳性能）
- 如需要可减少进度更新频率

**ModuleNotFoundError:**
- 确保已安装所有依赖: `pip install -r requirements.txt`
- 使用虚拟环境: `python3 -m venv venv && source venv/bin/activate`

## 技术细节 Technical Details

### 架构组件 Architecture

- **StreamingXMLParser**: 使用 `iterparse` 进行内存高效的 XML 处理
- **RecordParser**: 规范化 Apple Health 记录
- **WorkoutParser**: 解析运动数据和嵌套统计
- **ActivitySummaryParser**: 解析活动圆环数据
- **HealthDataAggregator**: 多级聚合引擎
- **CSVWriter**: 批量写入和自动文件管理
- **ProgressTracker**: 使用 tqdm 的实时反馈

### 设计决策 Design Decisions

1. **每种指标一个文件**: 使数据分析更容易，文件更易管理
2. **流式解析**: 能够处理大于可用内存的文件
3. **批量写入**: 平衡内存使用和磁盘 I/O 效率
4. **ISO 日期格式**: 标准化日期表示，实现跨平台兼容性
5. **三级聚合**: 提供多时间粒度的洞察（日/周/月）

### 数据流 Data Flow

```
Export.xml (2.2 GB)
    ↓
StreamingXMLParser (iterparse)
    ↓
RecordParser / WorkoutParser / ActivityParser
    ↓
CSVWriter (批量写入)
    ↓
Raw CSV Files (43 个指标 + workouts + activities)
    ↓
HealthDataAggregator
    ↓
Aggregated CSV Files (daily/weekly/monthly)
```

## 依赖项 Dependencies

```
python-dateutil>=2.8.0    # 日期解析
tqdm>=4.60.0              # 进度条
psutil>=5.8.0             # 内存监控
pandas>=1.3.0             # 数据聚合和分析
```

## 示例数据集 Example Dataset

该工具已在以下数据集上测试：
- **文件大小**: 2.2 GB XML
- **记录数**: 5,018,500 条健康记录
- **运动数**: 667 次运动
- **活动摘要**: 2,565 天
- **时间跨度**: 2018-12-25 至 2026-01-14（7+ 年）
- **指标类型**: 43 种不同的健康指标

## 版本历史 Version History

- **v0.3.0** (2026-01): Phase 3 - 数据聚合引擎
- **v0.2.0** (2026-01): Phase 2 - Workouts 和 Activities 支持
- **v0.1.0** (2026-01): Phase 1 - 核心 Records 转换

## 许可证 License

MIT License - 可自由使用和修改。

## 贡献 Contributing

欢迎提交 issues 和 pull requests！

## 作者 Author

Created with Claude Sonnet 4.5
