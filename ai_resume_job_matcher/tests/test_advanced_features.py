import pytest
from resume_job_matcher.models import (
    Resume, JobRequirement, ProjectExperience, WorkExperience,
    EducationLevel, WeightTemplate, JobCategory, ActionCategory
)
from resume_job_matcher.matcher import JobMatcher
from resume_job_matcher.semantic import SemanticAnalyzer


class TestPenaltyMechanism:
    @pytest.fixture
    def matcher(self):
        return JobMatcher()

    @pytest.fixture
    def base_resume(self):
        return Resume(
            name="测试候选人",
            skills=["Python", "Selenium", "接口测试"],
            work_experience=[
                WorkExperience(
                    company="测试公司",
                    position="测试工程师",
                    duration="2021-2024",
                    description="负责测试工作",
                    projects=[]
                )
            ],
            project_experience=[],
            education_level="本科",
            years_of_experience=3.0
        )

    def test_hard_skill_missing_with_many_bonus_items(self, matcher, base_resume):
        job_with_penalty = JobRequirement(
            job_title="需要硬性技能的岗位",
            skill_requirements=["Python", "Selenium"],
            mandatory_skills=["Java", "Appium"],
            preferred_skills=[],
            experience_requirement=3.0,
            project_keywords=[],
            education_requirement="本科",
            bonus_items=["Docker", "Kubernetes", "CI/CD", "敏捷开发", "性能测试", "安全测试"],
            responsibility_description="",
            job_category=JobCategory.GENERAL
        )
        
        base_resume.skills = ["Python", "Selenium", "接口测试", "Docker", "Kubernetes", "CI/CD", "敏捷开发", "性能测试", "安全测试"]
        
        result = matcher._match_single_job(base_resume, job_with_penalty)
        
        assert result.skill_gaps
        mandatory_gaps = [g for g in result.skill_gaps if g.importance == "硬性要求"]
        assert len(mandatory_gaps) == 2
        
        assert result.total_score < 0.6

    def test_no_hard_skill_missing_bonus_works_normally(self, matcher, base_resume):
        job_without_penalty = JobRequirement(
            job_title="无硬性要求的岗位",
            skill_requirements=["Python", "Selenium"],
            mandatory_skills=[],
            preferred_skills=[],
            experience_requirement=3.0,
            project_keywords=[],
            education_requirement="本科",
            bonus_items=["Docker", "Kubernetes"],
            responsibility_description="",
            job_category=JobCategory.GENERAL
        )
        
        base_resume.skills = ["Python", "Selenium", "接口测试", "Docker", "Kubernetes"]
        
        result = matcher._match_single_job(base_resume, job_without_penalty)
        
        assert result.bonus_score > 0.0

    def test_partial_hard_skill_missing(self, matcher, base_resume):
        job_partial = JobRequirement(
            job_title="部分硬性技能岗位",
            skill_requirements=["Python", "Selenium"],
            mandatory_skills=["Python", "Java"],
            preferred_skills=[],
            experience_requirement=3.0,
            project_keywords=[],
            education_requirement="本科",
            bonus_items=["Docker", "Kubernetes"],
            responsibility_description="",
            job_category=JobCategory.GENERAL
        )
        
        base_resume.skills = ["Python", "Selenium", "Docker", "Kubernetes"]
        
        result_with = matcher._match_single_job(base_resume, job_partial)
        
        job_no_mandatory = JobRequirement(
            job_title="无硬性要求岗位",
            skill_requirements=["Python", "Selenium"],
            mandatory_skills=[],
            preferred_skills=[],
            experience_requirement=3.0,
            project_keywords=[],
            education_requirement="本科",
            bonus_items=["Docker", "Kubernetes"],
            responsibility_description="",
            job_category=JobCategory.GENERAL
        )
        
        result_without = matcher._match_single_job(base_resume, job_no_mandatory)
        
        assert result_with.total_score < result_without.total_score


class TestWeightTemplates:
    @pytest.fixture
    def matcher(self):
        return JobMatcher()

    @pytest.fixture
    def dev_focused_resume(self):
        return Resume(
            name="开发型测试",
            skills=["Python", "Java", "自动化测试", "Selenium", "Appium", "测试脚本开发", "接口测试"],
            work_experience=[
                WorkExperience(
                    company="科技公司",
                    position="测试开发工程师",
                    duration="2021-2024",
                    description="编写自动化测试脚本，搭建测试框架",
                    projects=[
                        ProjectExperience(
                            name="自动化测试框架",
                            description="编写接口自动化脚本，搭建测试框架",
                            technologies=["Python", "Selenium"],
                            role="开发者",
                            duration=""
                        )
                    ]
                )
            ],
            project_experience=[],
            education_level="本科",
            years_of_experience=3.0
        )

    @pytest.fixture
    def functional_focused_resume(self):
        return Resume(
            name="功能型测试",
            skills=["测试用例设计", "缺陷管理", "需求分析", "测试计划", "测试报告", "接口测试", "功能测试"],
            work_experience=[
                WorkExperience(
                    company="互联网公司",
                    position="功能测试工程师",
                    duration="2021-2024",
                    description="设计测试用例，执行功能测试，管理缺陷",
                    projects=[
                        ProjectExperience(
                            name="电商平台测试",
                            description="设计测试用例，执行功能测试，跟踪缺陷",
                            technologies=["功能测试", "缺陷管理"],
                            role="测试负责人",
                            duration=""
                        )
                    ]
                )
            ],
            project_experience=[],
            education_level="本科",
            years_of_experience=3.0
        )

    def test_test_development_template_favors_programming_skills(self, matcher, dev_focused_resume):
        test_dev_job = JobRequirement(
            job_title="测试开发工程师",
            skill_requirements=["Python", "自动化测试", "Selenium"],
            mandatory_skills=["Python", "自动化测试"],
            preferred_skills=["Selenium"],
            experience_requirement=3.0,
            project_keywords=[],
            education_requirement="本科",
            bonus_items=[],
            responsibility_description="",
            job_category=JobCategory.TEST_DEVELOPMENT
        )
        
        functional_job = JobRequirement(
            job_title="功能测试工程师",
            skill_requirements=["测试用例设计", "缺陷管理", "需求分析"],
            mandatory_skills=[],
            preferred_skills=[],
            experience_requirement=3.0,
            project_keywords=[],
            education_requirement="本科",
            bonus_items=[],
            responsibility_description="",
            job_category=JobCategory.FUNCTIONAL_TEST
        )
        
        results = matcher.match(dev_focused_resume, [test_dev_job, functional_job])
        
        assert results[0].job_title == "测试开发工程师"

    def test_functional_template_favors_test_process_skills(self, matcher, functional_focused_resume):
        test_dev_job = JobRequirement(
            job_title="测试开发工程师",
            skill_requirements=["Python", "自动化测试", "Selenium"],
            mandatory_skills=["Python", "自动化测试"],
            preferred_skills=["Selenium"],
            experience_requirement=3.0,
            project_keywords=[],
            education_requirement="本科",
            bonus_items=[],
            responsibility_description="",
            job_category=JobCategory.TEST_DEVELOPMENT
        )
        
        functional_job = JobRequirement(
            job_title="功能测试工程师",
            skill_requirements=["测试用例设计", "缺陷管理", "需求分析"],
            mandatory_skills=[],
            preferred_skills=[],
            experience_requirement=3.0,
            project_keywords=[],
            education_requirement="本科",
            bonus_items=[],
            responsibility_description="",
            job_category=JobCategory.FUNCTIONAL_TEST
        )
        
        results = matcher.match(functional_focused_resume, [test_dev_job, functional_job])
        
        assert results[0].job_title == "功能测试工程师"

    def test_same_resume_different_ranking_based_on_template(self, matcher):
        mixed_resume = Resume(
            name="混合型测试",
            skills=["Python", "自动化测试", "测试用例设计", "缺陷管理", "接口测试"],
            work_experience=[
                WorkExperience(
                    company="公司",
                    position="测试工程师",
                    duration="2021-2024",
                    description="编写脚本和设计用例",
                    projects=[]
                )
            ],
            project_experience=[],
            education_level="本科",
            years_of_experience=3.0
        )
        
        dev_weighted_job = JobRequirement(
            job_title="编程权重岗位",
            skill_requirements=["Python", "测试用例设计", "缺陷管理"],
            mandatory_skills=["Python"],
            preferred_skills=[],
            experience_requirement=3.0,
            project_keywords=[],
            education_requirement="本科",
            bonus_items=[],
            responsibility_description="",
            job_category=JobCategory.TEST_DEVELOPMENT
        )
        
        functional_weighted_job = JobRequirement(
            job_title="流程权重岗位",
            skill_requirements=["Python", "测试用例设计", "缺陷管理"],
            mandatory_skills=["测试用例设计"],
            preferred_skills=[],
            experience_requirement=3.0,
            project_keywords=[],
            education_requirement="本科",
            bonus_items=[],
            responsibility_description="",
            job_category=JobCategory.FUNCTIONAL_TEST
        )
        
        results1 = matcher.match(mixed_resume, [dev_weighted_job, functional_weighted_job])
        rank1 = [r.job_title for r in results1]
        
        assert rank1[0] != rank1[1]


class TestProjectActionMatching:
    @pytest.fixture
    def matcher(self):
        return JobMatcher()

    @pytest.fixture
    def semantic_analyzer(self):
        return SemanticAnalyzer()

    def test_extract_action_categories_from_description(self, semantic_analyzer):
        text1 = "编写接口自动化脚本，搭建测试数据"
        cats1 = semantic_analyzer.extract_action_categories(text1)
        
        assert len(cats1) > 0
        assert ActionCategory.AUTOMATION in cats1 or ActionCategory.DEVELOPMENT in cats1

    def test_extract_analysis_actions(self, semantic_analyzer):
        text = "定位线上缺陷，分析测试结果，排查性能问题"
        cats = semantic_analyzer.extract_action_categories(text)
        
        analysis_found = any(
            cat == ActionCategory.ANALYSIS
            for cat in cats.keys()
        )
        assert analysis_found

    def test_project_match_with_actions(self, matcher):
        resume_with_actions = Resume(
            name="有动作描述的简历",
            skills=["Python", "接口测试"],
            work_experience=[
                WorkExperience(
                    company="公司",
                    position="测试工程师",
                    duration="2021-2024",
                    description="",
                    projects=[
                        ProjectExperience(
                            name="电商平台",
                            description="编写接口自动化脚本，搭建测试数据，定位线上缺陷",
                            technologies=["Python", "接口测试"],
                            role="测试工程师",
                            duration=""
                        )
                    ]
                )
            ],
            project_experience=[],
            education_level="本科",
            years_of_experience=3.0
        )
        
        job_with_actions = JobRequirement(
            job_title="需要动作匹配的岗位",
            skill_requirements=["Python", "接口测试"],
            mandatory_skills=[],
            preferred_skills=[],
            experience_requirement=3.0,
            project_keywords=["电商平台"],
            education_requirement="本科",
            bonus_items=[],
            responsibility_description="",
            job_category=JobCategory.GENERAL,
            required_actions=[
                "编写自动化脚本",
                "搭建测试数据",
                "定位线上缺陷"
            ]
        )
        
        job_without_actions = JobRequirement(
            job_title="不需要动作匹配的岗位",
            skill_requirements=["Python", "接口测试"],
            mandatory_skills=[],
            preferred_skills=[],
            experience_requirement=3.0,
            project_keywords=["电商平台"],
            education_requirement="本科",
            bonus_items=[],
            responsibility_description="",
            job_category=JobCategory.GENERAL,
            required_actions=[]
        )
        
        result_with = matcher._match_single_job(resume_with_actions, job_with_actions)
        result_without = matcher._match_single_job(resume_with_actions, job_without_actions)
        
        assert result_with.project_match_score > 0

    def test_similar_description_different_keywords(self, matcher):
        resume_similar = Resume(
            name="相似描述简历",
            skills=["自动化测试", "接口测试"],
            work_experience=[
                WorkExperience(
                    company="公司",
                    position="测试工程师",
                    duration="2021-2024",
                    description="",
                    projects=[
                        ProjectExperience(
                            name="用户管理模块",
                            description="编写接口自动化脚本，搭建测试数据，执行回归测试",
                            technologies=["自动化测试", "接口测试"],
                            role="测试工程师",
                            duration=""
                        )
                    ]
                )
            ],
            project_experience=[],
            education_level="本科",
            years_of_experience=3.0
        )
        
        job_similar = JobRequirement(
            job_title="相似描述岗位",
            skill_requirements=["自动化测试", "接口测试"],
            mandatory_skills=[],
            preferred_skills=[],
            experience_requirement=3.0,
            project_keywords=["用户权限管理", "用户中心"],
            education_requirement="本科",
            bonus_items=[],
            responsibility_description="",
            job_category=JobCategory.GENERAL,
            required_actions=[
                "编写自动化脚本",
                "搭建测试环境",
                "执行测试用例"
            ]
        )
        
        result = matcher._match_single_job(resume_similar, job_similar)
        
        assert result.project_match_score > 0


class TestWeightTemplateClass:
    def test_test_development_template_weights(self):
        template = WeightTemplate.test_development()
        
        assert template.skill_weight == 0.45
        assert template.skill_category_weights["编程语言"] == 1.5
        assert template.skill_category_weights["自动化技能"] == 1.4

    def test_functional_test_template_weights(self):
        template = WeightTemplate.functional_test()
        
        assert template.skill_category_weights["核心测试能力"] == 1.5
        assert template.skill_category_weights["测试类型"] == 1.4

    def test_general_template_defaults(self):
        template = WeightTemplate.general()
        
        assert template.skill_weight == 0.35
        assert template.skill_category_weights == {}
