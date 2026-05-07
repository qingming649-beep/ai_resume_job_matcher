# 简历与岗位匹配分析工具

一个基于语义分析的智能简历-岗位匹配工具，支持多维度评分、语义相似度匹配、硬性技能惩罚机制和岗位权重模板。

## 功能特性

- **语义相似度匹配**：识别"接口测试"与"API测试"、"自动化测试"与"测试脚本开发"等语义相近的技能
- **多维度评分**：技能、经验、项目、学历、加分项五个维度加权评分
- **硬性技能惩罚**：硬性要求缺失时，加分项作用受限，避免靠软性加分抬高总分
- **岗位权重模板**：测试开发、功能测试、性能测试、移动端测试等不同岗位类型有不同权重偏好
- **项目动作匹配**：基于项目描述中的动作动词判断相关度（如"编写脚本"、"定位缺陷"、"搭建环境"）
- **智能建议**：提供技能缺口分析、改进建议和简历修改建议

## 项目结构

```
ai_resume_job_matcher/
├── resume_job_matcher/          # 核心包
│   ├── __init__.py             # 包入口
│   ├── __main__.py             # 命令行执行入口
│   ├── cli.py                  # 命令行界面
│   ├── models.py               # 数据模型定义
│   ├── semantic.py             # 语义相似度分析
│   └── matcher.py              # 核心匹配算法
├── examples/                    # 样例数据
│   ├── sample_resume.json      # 样例简历数据
│   └── sample_jobs.json        # 样例岗位数据
├── tests/                       # 测试用例
│   ├── test_semantic.py        # 语义分析测试
│   ├── test_matcher.py         # 匹配算法测试
│   └── test_advanced_features.py # 高级功能测试
├── requirements.txt             # 依赖文件
└── README.md                   # 本文档
```

## 输入 JSON 字段说明

### 简历数据 (resume.json)

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| name | string | 是 | 候选人姓名 |
| skills | array[string] | 是 | 技能列表 |
| years_of_experience | float | 是 | 工作年限 |
| education_level | string | 是 | 学历（高中/大专/本科/硕士/博士） |
| education_major | string | 否 | 专业 |
| work_experience | array[object] | 是 | 工作经验列表 |
| work_experience[].company | string | 是 | 公司名称 |
| work_experience[].position | string | 是 | 职位 |
| work_experience[].duration | string | 否 | 在职时间 |
| work_experience[].description | string | 是 | 工作描述 |
| work_experience[].projects | array[object] | 否 | 项目列表 |
| project_experience | array[object] | 否 | 额外项目经验 |

**项目对象字段**：
| 字段 | 类型 | 说明 |
|------|------|------|
| name | string | 项目名称 |
| description | string | 项目描述 |
| technologies | array[string] | 使用技术 |
| role | string | 角色 |
| duration | string | 持续时间 |

### 岗位数据 (jobs.json)

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| job_title | string | 是 | 岗位名称 |
| skill_requirements | array[string] | 是 | 技能要求 |
| mandatory_skills | array[string] | 否 | 硬性技能要求（缺失会严重扣分） |
| preferred_skills | array[string] | 否 | 优先技能要求 |
| experience_requirement | float | 是 | 经验要求（年） |
| project_keywords | array[string] | 否 | 项目关键词 |
| education_requirement | string | 是 | 学历要求 |
| bonus_items | array[string] | 否 | 加分项 |
| responsibility_description | string | 否 | 职责描述 |
| job_category | string | 否 | 岗位类型（用于选择权重模板） |
| required_actions | array[string] | 否 | 要求的工作动作描述 |

**岗位类型 (job_category) 可选值**：
- `"测试开发"` - 测试开发工程师
- `"功能测试"` - 功能测试工程师
- `"性能测试"` - 性能测试工程师
- `"安全测试"` - 安全测试工程师
- `"移动端测试"` - 移动端测试工程师
- `"通用测试"` - 默认通用模板

## 岗位权重模板

### 权重模板概述

不同岗位类型对技能和经验的重视程度不同，系统提供了预置的权重模板。

### 各模板权重配置

#### 1. 测试开发模板 (`测试开发`)

**基础权重**：
| 维度 | 权重 |
|------|------|
| 技能 | 45% |
| 经验 | 15% |
| 项目 | 25% |
| 学历 | 10% |
| 加分项 | 5% |

**技能类别权重**（系数越高越重要）：
| 类别 | 系数 | 说明 |
|------|------|------|
| 编程语言 | 1.5x | 最重要（Python/Java等） |
| 自动化技能 | 1.4x | 很重要（自动化测试/脚本开发） |
| 测试工具 | 1.2x | 较重要（Selenium/Appium等） |
| 技术能力 | 1.1x | 重要（Linux/Docker等） |
| 测试类型 | 1.0x | 一般 |
| 核心测试能力 | 0.8x | 较低 |
| 开发流程 | 0.7x | 最低 |

**动作类别权重**：
| 类别 | 系数 | 说明 |
|------|------|------|
| 开发动作 | 1.5x | 编写/实现/搭建 |
| 自动化 | 1.4x | 自动化脚本/框架 |

#### 2. 功能测试模板 (`功能测试`)

**技能类别权重**：
| 类别 | 系数 | 说明 |
|------|------|------|
| 核心测试能力 | 1.5x | 最重要（用例设计/缺陷管理） |
| 测试类型 | 1.4x | 很重要（功能/接口测试） |
| 测试工具 | 1.1x | 较重要 |
| 自动化技能 | 1.0x | 一般 |
| 技术能力 | 0.9x | 较低 |
| 编程语言 | 0.7x | 最低 |

**动作类别权重**：
| 类别 | 系数 | 说明 |
|------|------|------|
| 测试设计 | 1.5x | 设计用例/方案 |
| 测试执行 | 1.4x | 执行测试/验证结果 |
| 分析定位 | 1.3x | 定位缺陷/分析问题 |
| 流程管理 | 1.2x | 管理缺陷/跟踪进度 |
| 沟通协调 | 1.1x | 参与评审/沟通需求 |

#### 3. 性能测试模板 (`性能测试`)

**基础权重**：
| 维度 | 权重 |
|------|------|
| 技能 | 40% |
| 经验 | 18% |
| 项目 | 22% |
| 学历 | 12% |
| 加分项 | 8% |

**技能类别权重**：
| 类别 | 系数 |
|------|------|
| 测试类型 | 1.5x |
| 测试工具 | 1.4x |
| 技术能力 | 1.3x |

#### 4. 移动端测试模板 (`移动端测试`)

**基础权重**：
| 维度 | 权重 |
|------|------|
| 技能 | 38% |
| 经验 | 18% |
| 项目 | 24% |
| 学历 | 12% |
| 加分项 | 8% |

#### 5. 通用测试模板 (`通用测试`)

使用默认均衡权重配置。

## 硬性技能缺失惩罚机制

### 惩罚规则

当岗位设置了 `mandatory_skills`（硬性技能要求）且简历缺失这些技能时，系统会应用严格的惩罚机制。

### 惩罚配置参数

```python
{
    "base_penalty": 0.3,           # 基础惩罚（只要有缺失就扣30%）
    "per_missing_penalty": 0.15,   # 每缺失一项额外扣15%
    "max_penalty_ratio": 0.6,      # 最大惩罚不超过基础分的60%
    "bonus_cap": 0.05,              # 硬性缺失时加分项最多贡献5%
}
```

### 惩罚示例

**场景1**：岗位有2项硬性技能，简历全部缺失

```
基础分：60分
硬性缺失：2项
惩罚计算：
  基础惩罚：30%
  额外惩罚：2 × 15% = 30%
  总惩罚：min(60%, 60分 × 60%) = 36分
惩罚后得分：60 - 36 = 24分
加分项贡献：最多5分（而不是正常的10分）
```

**场景2**：岗位无硬性技能要求

```
加分项正常贡献，无惩罚机制
```

### 输出标识

在匹配报告中，硬性技能缺失会显示"惩罚说明"部分：

```
[惩罚说明] （得分：0.0）
  ⚠️ 硬性技能缺失 2 项，已应用惩罚
     注：硬性技能缺失时，加分项作用受限
```

## 项目动作匹配规则

### 动作类别定义

系统将项目描述中的动作动词归类为以下8个类别：

| 类别 | 说明 | 典型动词 | 典型描述示例 |
|------|------|----------|--------------|
| 开发动作 | 编码、开发、搭建类 | 编写、实现、搭建、设计、开发 | 编写自动化脚本、搭建测试框架 |
| 测试设计 | 测试计划、用例设计 | 设计、制定、规划、分析 | 设计测试用例、制定测试计划 |
| 测试执行 | 测试执行、验证 | 执行、运行、测试、验证 | 执行测试用例、运行自动化测试 |
| 分析定位 | 问题分析、缺陷定位 | 定位、分析、排查、追踪 | 定位线上缺陷、排查性能问题 |
| 自动化 | 自动化相关 | 自动化、脚本、框架 | 编写自动化脚本、搭建自动化框架 |
| 环境搭建 | 环境、数据准备 | 搭建、配置、部署、准备 | 搭建测试环境、准备测试数据 |
| 流程管理 | 缺陷、进度管理 | 管理、跟踪、协调、报告 | 管理缺陷流程、编写测试报告 |
| 沟通协调 | 评审、沟通类 | 沟通、协调、参与、评审 | 参与需求评审、沟通开发进度 |

### 动作匹配算法

1. **分词处理**：使用 jieba 对项目描述进行分词
2. **动词识别**：识别描述中的动作动词
3. **类别匹配**：根据动词和短语匹配动作类别
4. **权重计算**：根据岗位模板应用不同权重

### 项目匹配权重分配

| 维度 | 权重 | 说明 |
|------|------|------|
| 关键词匹配 | 40% | 项目关键词的语义匹配 |
| 动作匹配 | 60% | 动作描述的类别匹配 |

### 示例

**简历项目描述**：
```
"编写接口自动化脚本，搭建测试数据，定位线上缺陷，执行回归测试"
```

**提取的动作类别及分数**：
- 自动化：0.8分（"编写自动化脚本"）
- 分析定位：0.7分（"定位线上缺陷"）
- 测试执行：0.6分（"执行回归测试"）
- 环境搭建：0.5分（"搭建测试数据"）

**岗位要求的动作**：
```
required_actions: [
    "编写自动化脚本",
    "搭建测试环境",
    "定位线上缺陷"
]
```

**匹配结果**：
- 动作匹配得分：(0.8 + 0.5 + 0.7) / 3 = 0.67 分
- 最终项目匹配分 = 关键词分×40% + 动作分×60%

## 运行命令

### 安装依赖

```bash
pip install -r requirements.txt
```

### 使用样例数据运行

```bash
python -m resume_job_matcher --sample
```

### 使用自定义数据运行

```bash
python -m resume_job_matcher --resume resume.json --jobs jobs.json
```

### 输出到文件

```bash
python -m resume_job_matcher --sample --output result.txt
```

### 查看帮助

```bash
python -m resume_job_matcher --help
```

## 测试命令

### 运行所有测试

```bash
pytest tests/ -v
```

### 运行指定测试文件

```bash
pytest tests/test_advanced_features.py -v
```

### 运行指定测试类

```bash
pytest tests/test_advanced_features.py::TestPenaltyMechanism -v
```

## 验证结果

### 测试验证结果 (2026-05-05)

```
================================================ test session starts =================================================
platform win32 -- Python 3.13.7, pytest-9.0.3
collected 62 items

tests/test_advanced_features.py::TestPenaltyMechanism::test_hard_skill_missing_with_many_bonus_items PASSED
tests/test_advanced_features.py::TestPenaltyMechanism::test_no_hard_skill_missing_bonus_works_normally PASSED
tests/test_advanced_features.py::TestPenaltyMechanism::test_partial_hard_skill_missing PASSED
tests/test_advanced_features.py::TestWeightTemplates::test_test_development_template_favors_programming_skills PASSED
tests/test_advanced_features.py::TestWeightTemplates::test_functional_template_favors_test_process_skills PASSED
tests/test_advanced_features.py::TestWeightTemplates::test_same_resume_different_ranking_based_on_template PASSED
tests/test_advanced_features.py::TestProjectActionMatching::test_extract_action_categories_from_description PASSED
tests/test_advanced_features.py::TestProjectActionMatching::test_extract_analysis_actions PASSED
tests/test_advanced_features.py::TestProjectActionMatching::test_project_match_with_actions PASSED
tests/test_advanced_features.py::TestProjectActionMatching::test_similar_description_different_keywords PASSED
tests/test_advanced_features.py::TestWeightTemplateClass::test_test_development_template_weights PASSED
tests/test_advanced_features.py::TestWeightTemplateClass::test_functional_test_template_weights PASSED
tests/test_advanced_features.py::TestWeightTemplateClass::test_general_template_defaults PASSED
tests/test_matcher.py::TestJobMatcher::test_init PASSED
tests/test_matcher.py::TestJobMatcher::test_match_returns_sorted_results PASSED
tests/test_matcher.py::TestJobMatcher::test_calculate_skill_match_full_match PASSED
tests/test_matcher.py::TestJobMatcher::test_calculate_skill_match_partial_match PASSED
tests/test_matcher.py::TestJobMatcher::test_calculate_experience_match_exact PASSED
tests/test_matcher.py::TestJobMatcher::test_calculate_experience_match_more PASSED
tests/test_matcher.py::TestJobMatcher::test_calculate_experience_match_less PASSED
tests/test_matcher.py::TestJobMatcher::test_calculate_project_match PASSED
tests/test_matcher.py::TestJobMatcher::test_calculate_project_match_no_keywords PASSED
tests/test_matcher.py::TestJobMatcher::test_calculate_education_match_exact PASSED
tests/test_matcher.py::TestJobMatcher::test_calculate_education_match_higher PASSED
tests/test_matcher.py::TestJobMatcher::test_calculate_education_match_lower PASSED
tests/test_matcher.py::TestJobMatcher::test_calculate_bonus_match_with_match PASSED
tests/test_matcher.py::TestJobMatcher::test_calculate_bonus_match_no_match PASSED
tests/test_matcher.py::TestJobMatcher::test_calculate_bonus_match_no_bonus_items PASSED
tests/test_matcher.py::TestJobMatcher::test_calculate_total_score PASSED
tests/test_matcher.py::TestJobMatcher::test_calculate_total_score_with_penalty PASSED
tests/test_matcher.py::TestJobMatcher::test_build_match_reasons PASSED
tests/test_matcher.py::TestJobMatcher::test_build_skill_gaps PASSED
tests/test_matcher.py::TestJobMatcher::test_full_match_result PASSED
tests/test_matcher.py::TestJobMatcher::test_semantic_skill_matching_in_matcher PASSED
tests/test_matcher.py::TestEducationLevel::test_from_string_valid PASSED
tests/test_matcher.py::TestEducationLevel::test_from_string_invalid PASSED
tests/test_matcher.py::TestEducationLevel::test_get_order PASSED
tests/test_matcher.py::TestEducationLevel::test_compare PASSED
tests/test_semantic.py::TestSemanticAnalyzer::test_init PASSED
tests/test_semantic.py::TestSemanticAnalyzer::test_synonym_category_exact_match PASSED
tests/test_semantic.py::TestSemanticAnalyzer::test_synonym_category_different PASSED
tests/test_semantic.py::TestSemanticAnalyzer::test_unknown_word_returns_original PASSED
tests/test_semantic.py::TestSemanticAnalyzer::test_calculate_similarity_exact_match PASSED
tests/test_semantic.py::TestSemanticAnalyzer::test_calculate_similarity_synonym_match PASSED
tests/test_semantic.py::TestSemanticAnalyzer::test_calculate_similarity_related_terms PASSED
tests/test_semantic.py::TestSemanticAnalyzer::test_calculate_similarity_different_terms PASSED
tests/test_semantic.py::TestSemanticAnalyzer::test_calculate_similarity_empty_string PASSED
tests/test_semantic.py::TestSemanticAnalyzer::test_tokenize_chinese PASSED
tests/test_semantic.py::TestSemanticAnalyzer::test_tokenize_english PASSED
tests/test_semantic.py::TestSemanticAnalyzer::test_tokenize_mixed PASSED
tests/test_semantic.py::TestSemanticAnalyzer::test_extract_keywords PASSED
tests/test_semantic.py::TestSemanticAnalyzer::test_match_skills_exact PASSED
tests/test_semantic.py::TestSemanticAnalyzer::test_match_skills_semantic PASSED
tests/test_semantic.py::TestSemanticAnalyzer::test_match_skills_unmatched PASSED
tests/test_semantic.py::TestSemanticAnalyzer::test_calculate_text_similarity PASSED
tests/test_semantic.py::TestSemanticAnalyzer::test_calculate_text_similarity_different PASSED
tests/test_semantic.py::TestSemanticAnalyzer::test_get_skill_category PASSED
tests/test_semantic.py::TestSemanticAnalyzer::test_get_skill_category_synonym PASSED
tests/test_semantic.py::TestSemanticAnalyzer::test_find_matching_keywords PASSED
tests/test_semantic.py::TestSemanticAnalyzer::test_case_insensitive_match PASSED
tests/test_semantic.py::TestSemanticAnalyzer::test_selenium_and_webdriver_synonym PASSED
tests/test_semantic.py::TestSemanticAnalyzer::test_jmeter_synonym PASSED

================================================= 62 passed in 0.66s ================================================= 
```

**测试结论**：62个测试用例全部通过，包括：
- 13个高级功能测试（惩罚机制、权重模板、动作匹配）
- 26个匹配算法测试
- 23个语义分析测试

### 样例运行结果 (2026-05-05)

```
候选人：张三
工作年限：3.5 年
学历：本科
匹配岗位数：4 个

【岗位推荐排名】
1. 高级自动化测试工程师 - 87.0 分
2. 接口测试工程师 - 87.0 分
3. 性能测试工程师 - 31.0 分
4. 移动端测试工程师 - 22.0 分
```

**关键观察**：
1. **前两名并列**：高级自动化测试工程师和接口测试工程师得分相同（87分）
   - 自动化岗位：技能匹配92分，项目匹配88分
   - 接口岗位：技能匹配97分，项目匹配58分
   - 展示了不同维度的平衡

2. **惩罚机制生效**：
   - 性能测试工程师：31分（缺失1项硬性技能"性能测试"）
   - 移动端测试工程师：22分（缺失2项硬性技能"移动端测试"和"APP测试"）
   - 两个岗位都显示"惩罚说明"

3. **语义匹配示例**：
   - 接口测试工程师的技能匹配中，"接口自动化测试"与简历的"自动化测试"实现语义匹配
   - 输出显示：`✓ 接口自动化测试（语义匹配：自动化测试）`

## 临时文件说明

### 当前存在的临时文件

运行测试和Python代码后，项目目录中会生成以下临时文件：

| 文件/目录 | 说明 | 是否保留建议 |
|-----------|------|--------------|
| `.pytest_cache/` | pytest运行时的缓存目录 | **建议删除** |
| `resume_job_matcher/__pycache__/` | Python字节码缓存 | **建议删除** |
| `tests/__pycache__/` | 测试文件的字节码缓存 | **建议删除** |

### 清理命令

如需清理临时文件，可执行以下命令：

**Windows PowerShell**：
```powershell
Remove-Item -Recurse -Force .pytest_cache
Remove-Item -Recurse -Force resume_job_matcher\__pycache__
Remove-Item -Recurse -Force tests\__pycache__
```

**Windows CMD**：
```cmd
rmdir /s /q .pytest_cache
rmdir /s /q resume_job_matcher\__pycache__
rmdir /s /q tests\__pycache__
```

### 注意事项

- 这些文件不会影响程序功能
- 它们是Python运行时自动生成的
- 重新运行程序或测试时会重新生成
- 如果要打包或提交代码，建议删除这些临时文件

## 同义词词典

系统内置了以下同义词映射：

| 主类别 | 同义词 |
|--------|--------|
| 接口测试 | 接口测试, API测试, api测试, 接口自动化 |
| 自动化测试 | 自动化测试, 测试自动化, 自动化, auto测试 |
| 测试脚本开发 | 测试脚本, 自动化脚本, 测试脚本开发, 脚本开发 |
| 性能测试 | 性能测试, 压力测试, 负载测试, 性能调优 |
| 安全测试 | 安全测试, 渗透测试, 安全审计, 漏洞扫描 |
| UI测试 | UI测试, 界面测试, 前端测试, GUI测试 |
| 移动端测试 | 移动端测试, APP测试, app测试, 移动测试, 安卓测试, iOS测试 |
| Web测试 | web测试, Web测试, 网页测试, 网站测试 |
| 接口自动化测试 | 接口自动化, API自动化, api自动化, 接口自动化测试 |
| Selenium | Selenium, selenium, WebDriver, webdriver |
| Appium | Appium, appium, 移动端自动化框架 |
| Postman | Postman, postman, 接口测试工具 |
| Jmeter | Jmeter, jmeter, JMeter, 性能测试工具 |
| Python | Python, python, PYTHON |
| Java | Java, java, JAVA |
| JavaScript | JavaScript, javascript, JS, js |
| 数据库 | SQL, sql, 数据库, MySQL, mysql, Oracle, oracle |
| 版本控制 | Git, git, 版本控制, SVN, svn |
| 敏捷开发 | 敏捷开发, Scrum, scrum, 敏捷 |
| CI/CD | CI/CD, ci/cd, 持续集成, 持续部署, DevOps, devops |
| Docker | Docker, docker, 容器化 |
| Linux | Linux, linux, Linux操作系统 |
| 缺陷管理 | 缺陷管理, bug管理, Bug管理, 缺陷跟踪 |
| 需求分析 | 需求分析, 需求评审, 需求管理 |
| 测试用例设计 | 测试用例, 用例设计, 测试案例 |
| 测试计划 | 测试计划, 测试方案, 测试策略 |
| 测试报告 | 测试报告, 测试总结, 质量报告 |

## 版本信息

- 版本：1.1.0
- 最后更新：2026-05-05
- Python版本要求：>= 3.8
