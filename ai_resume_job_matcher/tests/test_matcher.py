import pytest
from resume_job_matcher.models import (
    Resume, JobRequirement, ProjectExperience, WorkExperience,
    EducationLevel
)
from resume_job_matcher.matcher import JobMatcher
from resume_job_matcher.semantic import SemanticAnalyzer


class TestJobMatcher:
    @pytest.fixture
    def matcher(self):
        return JobMatcher()

    @pytest.fixture
    def sample_resume(self):
        return Resume(
            name="张三",
            skills=["接口测试", "Python", "Selenium", "Postman", "SQL", "Git"],
            work_experience=[
                WorkExperience(
                    company="某科技公司",
                    position="测试工程师",
                    duration="2021-2024",
                    description="负责电商平台测试工作",
                    projects=[
                        ProjectExperience(
                            name="电商平台系统",
                            description="负责接口测试和UI自动化测试",
                            technologies=["Python", "Selenium", "Postman"],
                            role="测试工程师",
                            duration="2022-2023"
                        )
                    ]
                )
            ],
            project_experience=[],
            education_level="本科",
            years_of_experience=3.0,
            education_major="计算机科学"
        )

    @pytest.fixture
    def matching_job(self):
        return JobRequirement(
            job_title="自动化测试工程师",
            skill_requirements=["接口测试", "Python", "Selenium", "Postman"],
            mandatory_skills=["接口测试", "Python"],
            preferred_skills=["Selenium"],
            experience_requirement=3.0,
            project_keywords=["电商平台", "接口测试", "自动化测试"],
            education_requirement="本科",
            bonus_items=["性能测试", "Docker"],
            responsibility_description="负责自动化测试工作"
        )

    @pytest.fixture
    def non_matching_job(self):
        return JobRequirement(
            job_title="移动端测试工程师",
            skill_requirements=["APP测试", "Appium", "移动端测试"],
            mandatory_skills=["APP测试", "Appium"],
            preferred_skills=["移动端测试"],
            experience_requirement=2.0,
            project_keywords=["移动应用", "APP测试"],
            education_requirement="本科",
            bonus_items=["性能测试"],
            responsibility_description="负责移动端测试工作"
        )

    def test_init(self, matcher):
        assert matcher is not None
        assert matcher.semantic is not None
        assert matcher.weights["skill"] == 0.35
        assert matcher.weights["experience"] == 0.20

    def test_match_returns_sorted_results(self, matcher, sample_resume, matching_job, non_matching_job):
        jobs = [non_matching_job, matching_job]
        results = matcher.match(sample_resume, jobs)
        
        assert len(results) == 2
        assert results[0].total_score >= results[1].total_score
        assert results[0].job_title == "自动化测试工程师"

    def test_calculate_skill_match_full_match(self, matcher, sample_resume, matching_job):
        job = matching_job
        job.mandatory_skills = ["接口测试", "Python"]
        job.preferred_skills = ["Selenium"]
        job.skill_requirements = ["接口测试", "Python", "Selenium", "Postman"]
        
        result = matcher._calculate_skill_match(sample_resume, job)
        
        assert result["score"] > 0.5
        assert result["hard_skills_missing"] == 0

    def test_calculate_skill_match_partial_match(self, matcher, sample_resume, non_matching_job):
        result = matcher._calculate_skill_match(sample_resume, non_matching_job)
        
        assert result["hard_skills_missing"] > 0

    def test_calculate_experience_match_exact(self, matcher, sample_resume, matching_job):
        result = matcher._calculate_experience_match(sample_resume, matching_job)
        
        assert result["score"] == 1.0
        assert result["required"] == 3.0
        assert result["actual"] == 3.0

    def test_calculate_experience_match_more(self, matcher, sample_resume, matching_job):
        matching_job.experience_requirement = 2.0
        result = matcher._calculate_experience_match(sample_resume, matching_job)
        
        assert result["score"] == 1.0

    def test_calculate_experience_match_less(self, matcher, sample_resume, matching_job):
        matching_job.experience_requirement = 5.0
        result = matcher._calculate_experience_match(sample_resume, matching_job)
        
        assert result["score"] < 1.0

    def test_calculate_project_match(self, matcher, sample_resume, matching_job):
        result = matcher._calculate_project_match(sample_resume, matching_job)
        
        assert result["score"] > 0.0
        assert len(result["matched"]) > 0

    def test_calculate_project_match_no_keywords(self, matcher, sample_resume, matching_job):
        matching_job.project_keywords = []
        result = matcher._calculate_project_match(sample_resume, matching_job)
        
        assert result["score"] == 0.8

    def test_calculate_education_match_exact(self, matcher, sample_resume, matching_job):
        result = matcher._calculate_education_match(sample_resume, matching_job)
        
        assert result["score"] == 1.0
        assert result["required"] == "本科"
        assert result["actual"] == "本科"

    def test_calculate_education_match_higher(self, matcher, sample_resume, matching_job):
        sample_resume.education_level = "硕士"
        matching_job.education_requirement = "本科"
        result = matcher._calculate_education_match(sample_resume, matching_job)
        
        assert result["score"] == 1.0

    def test_calculate_education_match_lower(self, matcher, sample_resume, matching_job):
        sample_resume.education_level = "大专"
        matching_job.education_requirement = "本科"
        result = matcher._calculate_education_match(sample_resume, matching_job)
        
        assert result["score"] < 1.0

    def test_calculate_bonus_match_with_match(self, matcher, sample_resume, matching_job):
        sample_resume.skills.append("性能测试")
        result = matcher._calculate_bonus_match(sample_resume, matching_job)
        
        assert result["score"] > 0.0

    def test_calculate_bonus_match_no_match(self, matcher, sample_resume, matching_job):
        result = matcher._calculate_bonus_match(sample_resume, matching_job)
        
        assert result["score"] >= 0.0

    def test_calculate_bonus_match_no_bonus_items(self, matcher, sample_resume, matching_job):
        matching_job.bonus_items = []
        result = matcher._calculate_bonus_match(sample_resume, matching_job)
        
        assert result["score"] == 0.0

    def test_calculate_total_score(self, matcher):
        total = matcher._calculate_total_score(
            skill_score=0.8,
            experience_score=1.0,
            project_score=0.7,
            education_score=1.0,
            bonus_score=0.5,
            hard_skills_missing=0
        )
        
        assert total > 0.0
        assert total <= 1.0

    def test_calculate_total_score_with_penalty(self, matcher):
        total_with_penalty = matcher._calculate_total_score(
            skill_score=0.8,
            experience_score=1.0,
            project_score=0.7,
            education_score=1.0,
            bonus_score=0.5,
            hard_skills_missing=2
        )
        
        total_without_penalty = matcher._calculate_total_score(
            skill_score=0.8,
            experience_score=1.0,
            project_score=0.7,
            education_score=1.0,
            bonus_score=0.5,
            hard_skills_missing=0
        )
        
        assert total_with_penalty <= total_without_penalty

    def test_build_match_reasons(self, matcher, sample_resume, matching_job):
        skill_result = matcher._calculate_skill_match(sample_resume, matching_job)
        exp_result = matcher._calculate_experience_match(sample_resume, matching_job)
        proj_result = matcher._calculate_project_match(sample_resume, matching_job)
        edu_result = matcher._calculate_education_match(sample_resume, matching_job)
        bonus_result = matcher._calculate_bonus_match(sample_resume, matching_job)
        
        reasons = matcher._build_match_reasons(
            skill_result, exp_result, proj_result, edu_result, bonus_result
        )
        
        assert len(reasons) > 0
        assert any(r.category == "技能匹配" for r in reasons)
        assert any(r.category == "经验匹配" for r in reasons)

    def test_build_skill_gaps(self, matcher, sample_resume, matching_job):
        job = JobRequirement(
            job_title="测试",
            skill_requirements=["不存在的技能1", "不存在的技能2"],
            mandatory_skills=["不存在的技能1"],
            preferred_skills=["不存在的技能2"],
            experience_requirement=1,
            project_keywords=[],
            education_requirement="本科",
            bonus_items=[],
            responsibility_description=""
        )
        
        skill_result = matcher._calculate_skill_match(sample_resume, job)
        gaps = matcher._build_skill_gaps(skill_result, job)
        
        assert len(gaps) > 0
        assert any(g.importance == "硬性要求" for g in gaps)
        assert any(g.importance == "优先要求" for g in gaps)

    def test_full_match_result(self, matcher, sample_resume, matching_job):
        result = matcher._match_single_job(sample_resume, matching_job)
        
        assert result.job_title == "自动化测试工程师"
        assert result.total_score > 0.0
        assert len(result.match_reasons) > 0
        assert isinstance(result.skill_gaps, list)
        assert isinstance(result.improvement_suggestions, list)
        assert isinstance(result.resume_modification_suggestions, list)

    def test_semantic_skill_matching_in_matcher(self, matcher):
        resume = Resume(
            name="测试者",
            skills=["API测试", "Selenium"],
            work_experience=[],
            project_experience=[],
            education_level="本科",
            years_of_experience=1.0
        )
        
        job = JobRequirement(
            job_title="测试工程师",
            skill_requirements=["接口测试", "Selenium"],
            mandatory_skills=["接口测试"],
            preferred_skills=["Selenium"],
            experience_requirement=1.0,
            project_keywords=[],
            education_requirement="本科",
            bonus_items=[],
            responsibility_description=""
        )
        
        result = matcher._match_single_job(resume, job)
        
        assert result.skill_match_score > 0.5


class TestEducationLevel:
    def test_from_string_valid(self):
        assert EducationLevel.from_string("本科") == EducationLevel.BACHELOR
        assert EducationLevel.from_string("硕士") == EducationLevel.MASTER
        assert EducationLevel.from_string("高中") == EducationLevel.HIGH_SCHOOL

    def test_from_string_invalid(self):
        assert EducationLevel.from_string("未知") == EducationLevel.BACHELOR

    def test_get_order(self):
        order = EducationLevel.get_order()
        assert len(order) == 5
        assert order[0] == EducationLevel.HIGH_SCHOOL
        assert order[-1] == EducationLevel.DOCTOR

    def test_compare(self):
        assert EducationLevel.BACHELOR.compare(EducationLevel.HIGH_SCHOOL) > 0
        assert EducationLevel.HIGH_SCHOOL.compare(EducationLevel.BACHELOR) < 0
        assert EducationLevel.BACHELOR.compare(EducationLevel.BACHELOR) == 0
