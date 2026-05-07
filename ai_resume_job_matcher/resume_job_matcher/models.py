from dataclasses import dataclass, field
from typing import List, Dict, Optional
from enum import Enum


class JobCategory(Enum):
    TEST_DEVELOPMENT = "测试开发"
    FUNCTIONAL_TEST = "功能测试"
    PERFORMANCE_TEST = "性能测试"
    SECURITY_TEST = "安全测试"
    MOBILE_TEST = "移动端测试"
    GENERAL = "通用测试"


class ActionCategory(Enum):
    DEVELOPMENT = "开发动作"
    TEST_DESIGN = "测试设计"
    TEST_EXECUTION = "测试执行"
    ANALYSIS = "分析定位"
    AUTOMATION = "自动化"
    ENVIRONMENT = "环境搭建"
    MANAGEMENT = "流程管理"
    COMMUNICATION = "沟通协调"


class EducationLevel(Enum):
    HIGH_SCHOOL = "高中"
    COLLEGE = "大专"
    BACHELOR = "本科"
    MASTER = "硕士"
    DOCTOR = "博士"

    @classmethod
    def from_string(cls, value: str) -> "EducationLevel":
        mapping = {
            "高中": cls.HIGH_SCHOOL,
            "大专": cls.COLLEGE,
            "本科": cls.BACHELOR,
            "硕士": cls.MASTER,
            "博士": cls.DOCTOR,
        }
        return mapping.get(value, cls.BACHELOR)

    @classmethod
    def get_order(cls) -> List["EducationLevel"]:
        return [
            cls.HIGH_SCHOOL,
            cls.COLLEGE,
            cls.BACHELOR,
            cls.MASTER,
            cls.DOCTOR,
        ]

    def compare(self, other: "EducationLevel") -> int:
        order = self.get_order()
        return order.index(self) - order.index(other)


@dataclass
class ProjectExperience:
    name: str
    description: str
    technologies: List[str]
    role: str
    duration: str


@dataclass
class WorkExperience:
    company: str
    position: str
    duration: str
    description: str
    projects: List[ProjectExperience]


@dataclass
class Resume:
    name: str
    skills: List[str]
    work_experience: List[WorkExperience]
    project_experience: List[ProjectExperience]
    education_level: str
    years_of_experience: float
    education_major: str = ""

    @property
    def all_skills(self) -> List[str]:
        skills = set(self.skills)
        for we in self.work_experience:
            for p in we.projects:
                skills.update(p.technologies)
        for p in self.project_experience:
            skills.update(p.technologies)
        return list(skills)

    @property
    def all_project_keywords(self) -> List[str]:
        keywords = []
        for we in self.work_experience:
            keywords.append(we.description)
            for p in we.projects:
                keywords.append(p.name)
                keywords.append(p.description)
                keywords.append(p.role)
        for p in self.project_experience:
            keywords.append(p.name)
            keywords.append(p.description)
            keywords.append(p.role)
        return keywords


@dataclass
class WeightTemplate:
    name: str
    category: JobCategory
    skill_weight: float = 0.35
    experience_weight: float = 0.20
    project_weight: float = 0.20
    education_weight: float = 0.15
    bonus_weight: float = 0.10
    skill_category_weights: Dict[str, float] = field(default_factory=dict)
    action_category_weights: Dict[str, float] = field(default_factory=dict)
    
    @classmethod
    def test_development(cls) -> "WeightTemplate":
        return cls(
            name="测试开发模板",
            category=JobCategory.TEST_DEVELOPMENT,
            skill_weight=0.45,
            experience_weight=0.15,
            project_weight=0.25,
            education_weight=0.10,
            bonus_weight=0.05,
            skill_category_weights={
                "编程语言": 1.5,
                "自动化技能": 1.4,
                "测试工具": 1.2,
                "技术能力": 1.1,
                "测试类型": 1.0,
                "核心测试能力": 0.8,
                "开发流程": 0.7,
            },
            action_category_weights={
                "开发动作": 1.5,
                "自动化": 1.4,
                "测试设计": 1.0,
                "测试执行": 0.9,
                "分析定位": 0.8,
                "环境搭建": 0.7,
                "流程管理": 0.6,
            }
        )
    
    @classmethod
    def functional_test(cls) -> "WeightTemplate":
        return cls(
            name="功能测试模板",
            category=JobCategory.FUNCTIONAL_TEST,
            skill_weight=0.30,
            experience_weight=0.20,
            project_weight=0.25,
            education_weight=0.15,
            bonus_weight=0.10,
            skill_category_weights={
                "核心测试能力": 1.5,
                "测试类型": 1.4,
                "测试工具": 1.1,
                "自动化技能": 1.0,
                "技术能力": 0.9,
                "编程语言": 0.7,
                "开发流程": 0.8,
            },
            action_category_weights={
                "测试设计": 1.5,
                "测试执行": 1.4,
                "分析定位": 1.3,
                "流程管理": 1.2,
                "沟通协调": 1.1,
                "环境搭建": 0.9,
                "自动化": 0.8,
                "开发动作": 0.6,
            }
        )
    
    @classmethod
    def performance_test(cls) -> "WeightTemplate":
        return cls(
            name="性能测试模板",
            category=JobCategory.PERFORMANCE_TEST,
            skill_weight=0.40,
            experience_weight=0.18,
            project_weight=0.22,
            education_weight=0.12,
            bonus_weight=0.08,
            skill_category_weights={
                "测试类型": 1.5,
                "测试工具": 1.4,
                "技术能力": 1.3,
                "编程语言": 1.1,
                "自动化技能": 1.0,
                "核心测试能力": 0.8,
            },
            action_category_weights={
                "测试设计": 1.4,
                "测试执行": 1.3,
                "分析定位": 1.5,
                "环境搭建": 1.2,
                "自动化": 1.0,
            }
        )
    
    @classmethod
    def mobile_test(cls) -> "WeightTemplate":
        return cls(
            name="移动端测试模板",
            category=JobCategory.MOBILE_TEST,
            skill_weight=0.38,
            experience_weight=0.18,
            project_weight=0.24,
            education_weight=0.12,
            bonus_weight=0.08,
            skill_category_weights={
                "测试类型": 1.5,
                "测试工具": 1.4,
                "自动化技能": 1.2,
                "编程语言": 1.0,
                "技术能力": 1.0,
            },
            action_category_weights={
                "测试设计": 1.3,
                "测试执行": 1.4,
                "分析定位": 1.2,
                "自动化": 1.3,
                "环境搭建": 1.1,
            }
        )
    
    @classmethod
    def general(cls) -> "WeightTemplate":
        return cls(
            name="通用模板",
            category=JobCategory.GENERAL,
            skill_weight=0.35,
            experience_weight=0.20,
            project_weight=0.20,
            education_weight=0.15,
            bonus_weight=0.10,
            skill_category_weights={},
            action_category_weights={}
        )


@dataclass
class JobRequirement:
    job_title: str
    skill_requirements: List[str]
    experience_requirement: float
    project_keywords: List[str]
    education_requirement: str
    bonus_items: List[str]
    responsibility_description: str
    mandatory_skills: List[str] = field(default_factory=list)
    preferred_skills: List[str] = field(default_factory=list)
    job_category: JobCategory = JobCategory.GENERAL
    required_actions: List[str] = field(default_factory=list)
    weight_template: Optional[WeightTemplate] = None
    
    def get_weight_template(self) -> WeightTemplate:
        if self.weight_template:
            return self.weight_template
        
        template_map = {
            JobCategory.TEST_DEVELOPMENT: WeightTemplate.test_development,
            JobCategory.FUNCTIONAL_TEST: WeightTemplate.functional_test,
            JobCategory.PERFORMANCE_TEST: WeightTemplate.performance_test,
            JobCategory.MOBILE_TEST: WeightTemplate.mobile_test,
        }
        
        template_factory = template_map.get(self.job_category, WeightTemplate.general)
        return template_factory()


@dataclass
class SkillGap:
    skill: str
    category: str
    importance: str
    suggestion: str


@dataclass
class MatchReason:
    category: str
    details: List[str]
    score: float


@dataclass
class MatchResult:
    job_title: str
    total_score: float
    skill_match_score: float
    experience_match_score: float
    project_match_score: float
    education_match_score: float
    bonus_score: float
    match_reasons: List[MatchReason]
    skill_gaps: List[SkillGap]
    improvement_suggestions: List[str]
    resume_modification_suggestions: List[str]
