import jieba
import re
from typing import List, Dict, Set, Tuple
from dataclasses import dataclass


from .models import ActionCategory


@dataclass
class SynonymGroup:
    words: Set[str]
    category: str


@dataclass
class ActionGroup:
    verbs: Set[str]
    category: ActionCategory
    examples: List[str]


class SemanticAnalyzer:
    def __init__(self):
        jieba.initialize()
        self.synonym_groups = self._init_synonym_groups()
        self.skill_categories = self._init_skill_categories()
        self.action_groups = self._init_action_groups()
        self._build_inverse_index()

    def _init_synonym_groups(self) -> List[SynonymGroup]:
        groups = [
            SynonymGroup(
                words={"接口测试", "API测试", "api测试", "接口自动化"},
                category="接口测试"
            ),
            SynonymGroup(
                words={"自动化测试", "测试自动化", "自动化", "auto测试"},
                category="自动化测试"
            ),
            SynonymGroup(
                words={"测试脚本", "自动化脚本", "测试脚本开发", "脚本开发"},
                category="测试脚本开发"
            ),
            SynonymGroup(
                words={"性能测试", "压力测试", "负载测试", "性能调优"},
                category="性能测试"
            ),
            SynonymGroup(
                words={"安全测试", "渗透测试", "安全审计", "漏洞扫描"},
                category="安全测试"
            ),
            SynonymGroup(
                words={"UI测试", "界面测试", "前端测试", "GUI测试"},
                category="UI测试"
            ),
            SynonymGroup(
                words={"移动端测试", "APP测试", "app测试", "移动测试", "安卓测试", "iOS测试"},
                category="移动端测试"
            ),
            SynonymGroup(
                words={"web测试", "Web测试", "网页测试", "网站测试"},
                category="Web测试"
            ),
            SynonymGroup(
                words={"接口自动化", "API自动化", "api自动化", "接口自动化测试"},
                category="接口自动化测试"
            ),
            SynonymGroup(
                words={"Selenium", "selenium", "WebDriver", "webdriver"},
                category="Selenium"
            ),
            SynonymGroup(
                words={"Appium", "appium", "移动端自动化框架"},
                category="Appium"
            ),
            SynonymGroup(
                words={"Postman", "postman", "接口测试工具"},
                category="Postman"
            ),
            SynonymGroup(
                words={"Jmeter", "jmeter", "JMeter", "性能测试工具"},
                category="Jmeter"
            ),
            SynonymGroup(
                words={"Python", "python", "PYTHON"},
                category="Python"
            ),
            SynonymGroup(
                words={"Java", "java", "JAVA"},
                category="Java"
            ),
            SynonymGroup(
                words={"JavaScript", "javascript", "JS", "js"},
                category="JavaScript"
            ),
            SynonymGroup(
                words={"SQL", "sql", "数据库", "MySQL", "mysql", "Oracle", "oracle"},
                category="数据库"
            ),
            SynonymGroup(
                words={"Git", "git", "版本控制", "SVN", "svn"},
                category="版本控制"
            ),
            SynonymGroup(
                words={"敏捷开发", "Scrum", "scrum", "敏捷"},
                category="敏捷开发"
            ),
            SynonymGroup(
                words={"CI/CD", "ci/cd", "持续集成", "持续部署", "DevOps", "devops"},
                category="CI/CD"
            ),
            SynonymGroup(
                words={"Docker", "docker", "容器化"},
                category="Docker"
            ),
            SynonymGroup(
                words={"Linux", "linux", "Linux操作系统"},
                category="Linux"
            ),
            SynonymGroup(
                words={"缺陷管理", "bug管理", "Bug管理", "缺陷跟踪"},
                category="缺陷管理"
            ),
            SynonymGroup(
                words={"需求分析", "需求评审", "需求管理"},
                category="需求分析"
            ),
            SynonymGroup(
                words={"测试用例", "用例设计", "测试案例"},
                category="测试用例设计"
            ),
            SynonymGroup(
                words={"测试计划", "测试方案", "测试策略"},
                category="测试计划"
            ),
            SynonymGroup(
                words={"测试报告", "测试总结", "质量报告"},
                category="测试报告"
            ),
        ]
        return groups

    def _init_skill_categories(self) -> Dict[str, str]:
        return {
            "测试用例设计": "核心测试能力",
            "测试计划": "核心测试能力",
            "测试报告": "核心测试能力",
            "需求分析": "核心测试能力",
            "缺陷管理": "核心测试能力",
            "接口测试": "测试类型",
            "Web测试": "测试类型",
            "移动端测试": "测试类型",
            "UI测试": "测试类型",
            "性能测试": "测试类型",
            "安全测试": "测试类型",
            "自动化测试": "自动化技能",
            "测试脚本开发": "自动化技能",
            "接口自动化测试": "自动化技能",
            "Selenium": "测试工具",
            "Appium": "测试工具",
            "Postman": "测试工具",
            "Jmeter": "测试工具",
            "Python": "编程语言",
            "Java": "编程语言",
            "JavaScript": "编程语言",
            "数据库": "技术能力",
            "版本控制": "技术能力",
            "Linux": "技术能力",
            "Docker": "技术能力",
            "CI/CD": "技术能力",
            "敏捷开发": "开发流程",
        }

    def _init_action_groups(self) -> List[ActionGroup]:
        groups = [
            ActionGroup(
                verbs={"开发", "编写", "实现", "搭建", "设计", "创建", "开发", "编码", "重构", "维护"},
                category=ActionCategory.DEVELOPMENT,
                examples=[
                    "编写接口自动化脚本",
                    "搭建测试数据",
                    "实现测试框架",
                    "设计测试工具",
                    "开发测试平台"
                ]
            ),
            ActionGroup(
                verbs={"设计", "编写", "制定", "规划", "设计", "分析"},
                category=ActionCategory.TEST_DESIGN,
                examples=[
                    "编写测试用例",
                    "设计测试方案",
                    "制定测试计划",
                    "设计测试场景",
                    "分析需求文档"
                ]
            ),
            ActionGroup(
                verbs={"执行", "运行", "测试", "验证", "检查", "对比"},
                category=ActionCategory.TEST_EXECUTION,
                examples=[
                    "执行测试用例",
                    "运行自动化测试",
                    "进行功能测试",
                    "验证测试结果",
                    "执行回归测试"
                ]
            ),
            ActionGroup(
                verbs={"定位", "分析", "排查", "追踪", "调查", "分析", "定位", "定位"},
                category=ActionCategory.ANALYSIS,
                examples=[
                    "定位线上缺陷",
                    "分析bug原因",
                    "排查性能问题",
                    "追踪测试进度",
                    "分析测试结果"
                ]
            ),
            ActionGroup(
                verbs={"自动化", "编写", "开发", "搭建", "维护", "优化"},
                category=ActionCategory.AUTOMATION,
                examples=[
                    "编写自动化脚本",
                    "搭建自动化框架",
                    "开发测试工具",
                    "维护自动化测试",
                    "优化自动化效率"
                ]
            ),
            ActionGroup(
                verbs={"搭建", "配置", "部署", "准备", "维护", "管理"},
                category=ActionCategory.ENVIRONMENT,
                examples=[
                    "搭建测试环境",
                    "配置测试数据",
                    "部署测试服务",
                    "准备测试数据",
                    "维护测试环境"
                ]
            ),
            ActionGroup(
                verbs={"管理", "跟踪", "协调", "跟进", "报告", "总结"},
                category=ActionCategory.MANAGEMENT,
                examples=[
                    "管理缺陷流程",
                    "跟踪bug进度",
                    "协调测试资源",
                    "编写测试报告",
                    "总结测试工作"
                ]
            ),
            ActionGroup(
                verbs={"沟通", "协调", "讨论", "参与", "评审", "同步"},
                category=ActionCategory.COMMUNICATION,
                examples=[
                    "沟通需求细节",
                    "协调开发进度",
                    "参与需求评审",
                    "讨论测试方案",
                    "同步测试进度"
                ]
            ),
        ]
        return groups

    def _build_inverse_index(self):
        self.word_to_group: Dict[str, SynonymGroup] = {}
        for group in self.synonym_groups:
            for word in group.words:
                self.word_to_group[word.lower()] = group

    def get_synonym_category(self, word: str) -> Tuple[str, bool]:
        word_lower = word.lower().strip()
        if word_lower in self.word_to_group:
            return self.word_to_group[word_lower].category, True
        return word, False

    def get_skill_category(self, skill: str) -> str:
        category, found = self.get_synonym_category(skill)
        return self.skill_categories.get(category, "其他技能")

    def calculate_similarity(self, str1: str, str2: str) -> float:
        if not str1 or not str2:
            return 0.0
        
        if str1.lower() == str2.lower():
            return 1.0
        
        cat1, found1 = self.get_synonym_category(str1)
        cat2, found2 = self.get_synonym_category(str2)
        
        if found1 and found2 and cat1 == cat2:
            return 0.9
        
        words1 = set(self.tokenize(str1))
        words2 = set(self.tokenize(str2))
        
        cat_words1 = set()
        for word in words1:
            cat, _ = self.get_synonym_category(word)
            cat_words1.add(cat)
        
        cat_words2 = set()
        for word in words2:
            cat, _ = self.get_synonym_category(word)
            cat_words2.add(cat)
        
        if not cat_words1 or not cat_words2:
            return 0.0
        
        intersection = cat_words1 & cat_words2
        union = cat_words1 | cat_words2
        
        jaccard = len(intersection) / len(union)
        
        return jaccard * 0.8

    def tokenize(self, text: str) -> List[str]:
        if not text:
            return []
        
        text = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9+#\s]', ' ', text)
        
        words = jieba.lcut(text)
        
        words = [w.strip() for w in words if w.strip() and len(w.strip()) > 0]
        
        return words

    def extract_keywords(self, text: str) -> List[str]:
        words = self.tokenize(text)
        
        single_words = []
        for word in words:
            if len(word) >= 2:
                single_words.append(word)
        
        bigrams = []
        for i in range(len(words) - 1):
            if len(words[i]) >= 1 and len(words[i + 1]) >= 1:
                bigram = words[i] + words[i + 1]
                bigrams.append(bigram)
        
        trigrams = []
        for i in range(len(words) - 2):
            if len(words[i]) >= 1 and len(words[i + 1]) >= 1 and len(words[i + 2]) >= 1:
                trigram = words[i] + words[i + 1] + words[i + 2]
                trigrams.append(trigram)
        
        all_keywords = single_words + bigrams + trigrams
        
        return list(set(all_keywords))

    def match_skills(self, resume_skills: List[str], job_skills: List[str]) -> Dict:
        matched = []
        unmatched = []
        partial_matches = []
        matched_categories = set()
        
        for job_skill in job_skills:
            best_match = None
            best_score = 0.0
            
            for resume_skill in resume_skills:
                score = self.calculate_similarity(job_skill, resume_skill)
                if score > best_score:
                    best_score = score
                    best_match = resume_skill
            
            if best_score >= 0.9:
                cat, _ = self.get_synonym_category(job_skill)
                matched_categories.add(cat)
                matched.append({
                    "job_skill": job_skill,
                    "resume_skill": best_match,
                    "score": best_score,
                    "match_type": "exact"
                })
            elif best_score >= 0.5:
                cat, _ = self.get_synonym_category(job_skill)
                matched_categories.add(cat)
                partial_matches.append({
                    "job_skill": job_skill,
                    "resume_skill": best_match,
                    "score": best_score,
                    "match_type": "semantic"
                })
            else:
                unmatched.append({
                    "skill": job_skill,
                    "score": best_score if best_match else 0.0
                })
        
        return {
            "matched": matched,
            "partial_matches": partial_matches,
            "unmatched": unmatched,
            "matched_categories": list(matched_categories)
        }

    def calculate_text_similarity(self, text1: str, text2: str) -> float:
        words1 = [w for w in self.tokenize(text1) if len(w) >= 2]
        words2 = [w for w in self.tokenize(text2) if len(w) >= 2]
        
        if not words1 or not words2:
            return 0.0
        
        cat_words1 = set()
        for word in words1:
            cat, _ = self.get_synonym_category(word)
            cat_words1.add(cat)
        
        cat_words2 = set()
        for word in words2:
            cat, _ = self.get_synonym_category(word)
            cat_words2.add(cat)
        
        intersection = cat_words1 & cat_words2
        union = cat_words1 | cat_words2
        
        if not union:
            return 0.0
        
        return len(intersection) / len(union)

    def find_matching_keywords(self, resume_texts: List[str], job_keywords: List[str]) -> Dict:
        all_resume_keywords = set()
        for text in resume_texts:
            all_resume_keywords.update(self.extract_keywords(text))
        
        matched = []
        unmatched = []
        
        for keyword in job_keywords:
            best_match = None
            best_score = 0.0
            
            for resume_keyword in all_resume_keywords:
                score = self.calculate_similarity(keyword, resume_keyword)
                if score > best_score:
                    best_score = score
                    best_match = resume_keyword
            
            if best_score >= 0.5:
                matched.append({
                    "job_keyword": keyword,
                    "resume_keyword": best_match,
                    "score": best_score
                })
            else:
                unmatched.append(keyword)
        
        return {
            "matched": matched,
            "unmatched": unmatched
        }

    def extract_action_categories(self, text: str) -> Dict[ActionCategory, float]:
        if not text:
            return {}
        
        words = self.tokenize(text)
        text_lower = text.lower()
        
        category_scores = {}
        
        for group in self.action_groups:
            score = 0.0
            matched_count = 0
            
            for verb in group.verbs:
                if verb in text:
                    score += 0.3
                    matched_count += 1
            
            for example in group.examples:
                example_words = self.tokenize(example)
                match_count = 0
                for ew in example_words:
                    if ew in words:
                        match_count += 1
                if match_count >= len(example_words) * 0.5:
                    score += 0.2
            
            if score > 0:
                category_scores[group.category] = min(score, 1.0)
        
        return category_scores

    def match_project_actions(
        self, 
        resume_project_texts: List[str], 
        job_required_actions: List[str],
        job_category_weights: Dict[str, float] = None
    ) -> Dict:
        if not job_required_actions:
            return {
                "score": 0.8,
                "matched": [],
                "unmatched": [],
                "action_category_scores": {}
            }
        
        resume_action_categories = {}
        for text in resume_project_texts:
            categories = self.extract_action_categories(text)
            for cat, score in categories.items():
                if cat in resume_action_categories:
                    resume_action_categories[cat] = max(resume_action_categories[cat], score)
                else:
                    resume_action_categories[cat] = score
        
        matched = []
        unmatched = []
        
        for required_action in job_required_actions:
            action_cats = self.extract_action_categories(required_action)
            if not action_cats:
                keywords = self.extract_keywords(required_action)
                found = False
                for text in resume_project_texts:
                    resume_keywords = set(self.extract_keywords(text))
                    for kw in keywords:
                        if kw in resume_keywords:
                            found = True
                            matched.append({
                                "job_action": required_action,
                                "match_type": "keyword",
                                "matched_keyword": kw,
                                "score": 0.6
                            })
                            break
                    if found:
                        break
                if not found:
                    unmatched.append(required_action)
            else:
                best_score = 0.0
                best_cat = None
                for cat, action_score in action_cats.items():
                    if cat in resume_action_categories:
                        score = min(action_score + resume_action_categories[cat], 1.0)
                        if score > best_score:
                            best_score = score
                            best_cat = cat
                
                if best_score >= 0.4:
                    matched.append({
                        "job_action": required_action,
                        "match_type": "action_category",
                        "category": best_cat.value if best_cat else None,
                        "score": best_score
                    })
                else:
                    unmatched.append(required_action)
        
        total = len(job_required_actions)
        if total == 0:
            final_score = 0.8
        else:
            matched_score = sum(m.get("score", 0.5) for m in matched)
            final_score = min(matched_score / total, 1.0)
        
        if job_category_weights:
            weighted_score = 0.0
            weight_sum = 0.0
            for cat, base_score in resume_action_categories.items():
                cat_name = cat.value
                weight = job_category_weights.get(cat_name, 1.0)
                weighted_score += base_score * weight
                weight_sum += weight
            if weight_sum > 0:
                final_score = (final_score + (weighted_score / weight_sum)) / 2
        
        return {
            "score": final_score,
            "matched": matched,
            "unmatched": unmatched,
            "action_category_scores": {cat.value: score for cat, score in resume_action_categories.items()}
        }
