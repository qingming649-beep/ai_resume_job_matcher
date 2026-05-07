import pytest
from resume_job_matcher.semantic import SemanticAnalyzer


class TestSemanticAnalyzer:
    @pytest.fixture
    def analyzer(self):
        return SemanticAnalyzer()

    def test_init(self, analyzer):
        assert analyzer is not None
        assert len(analyzer.synonym_groups) > 0
        assert len(analyzer.skill_categories) > 0

    def test_synonym_category_exact_match(self, analyzer):
        cat1, found1 = analyzer.get_synonym_category("接口测试")
        cat2, found2 = analyzer.get_synonym_category("API测试")
        
        assert found1 is True
        assert found2 is True
        assert cat1 == cat2

    def test_synonym_category_different(self, analyzer):
        cat1, _ = analyzer.get_synonym_category("接口测试")
        cat2, _ = analyzer.get_synonym_category("性能测试")
        
        assert cat1 != cat2

    def test_unknown_word_returns_original(self, analyzer):
        word, found = analyzer.get_synonym_category("完全未知的词汇123")
        
        assert found is False
        assert word == "完全未知的词汇123"

    def test_calculate_similarity_exact_match(self, analyzer):
        score = analyzer.calculate_similarity("接口测试", "接口测试")
        
        assert score == 1.0

    def test_calculate_similarity_synonym_match(self, analyzer):
        score = analyzer.calculate_similarity("接口测试", "API测试")
        
        assert score >= 0.8
        assert score <= 1.0

    def test_calculate_similarity_related_terms(self, analyzer):
        score = analyzer.calculate_similarity("自动化测试", "测试脚本开发")
        
        assert score >= 0.0

    def test_calculate_similarity_different_terms(self, analyzer):
        score = analyzer.calculate_similarity("接口测试", "财务报表")
        
        assert score < 0.5

    def test_calculate_similarity_empty_string(self, analyzer):
        assert analyzer.calculate_similarity("", "接口测试") == 0.0
        assert analyzer.calculate_similarity("接口测试", "") == 0.0
        assert analyzer.calculate_similarity("", "") == 0.0

    def test_tokenize_chinese(self, analyzer):
        result = analyzer.tokenize("我是测试工程师")
        
        assert len(result) > 0
        assert "测试" in result or "工程师" in result

    def test_tokenize_english(self, analyzer):
        result = analyzer.tokenize("Python Selenium testing")
        
        assert "Python" in result
        assert "Selenium" in result

    def test_tokenize_mixed(self, analyzer):
        result = analyzer.tokenize("Python接口测试自动化")
        
        assert len(result) > 0

    def test_extract_keywords(self, analyzer):
        text = "我会使用Python进行接口测试，熟悉Selenium和Postman工具"
        keywords = analyzer.extract_keywords(text)
        
        assert len(keywords) > 0
        assert "Python" in keywords or "接口测试" in keywords

    def test_match_skills_exact(self, analyzer):
        resume_skills = ["接口测试", "Python", "Selenium"]
        job_skills = ["接口测试", "Python"]
        
        result = analyzer.match_skills(resume_skills, job_skills)
        
        assert len(result["matched"]) == 2
        assert len(result["unmatched"]) == 0

    def test_match_skills_semantic(self, analyzer):
        resume_skills = ["API测试", "Python"]
        job_skills = ["接口测试", "Python"]
        
        result = analyzer.match_skills(resume_skills, job_skills)
        
        all_matched = result["matched"] + result["partial_matches"]
        matched_skills = [m.get("job_skill") for m in all_matched]
        
        assert "接口测试" in matched_skills

    def test_match_skills_unmatched(self, analyzer):
        resume_skills = ["接口测试"]
        job_skills = ["接口测试", "性能测试", "安全测试"]
        
        result = analyzer.match_skills(resume_skills, job_skills)
        
        assert len(result["unmatched"]) >= 2

    def test_calculate_text_similarity(self, analyzer):
        text1 = "负责电商平台的接口测试和UI自动化测试"
        text2 = "负责电商系统的API测试和界面自动化测试"
        
        score = analyzer.calculate_text_similarity(text1, text2)
        
        assert score > 0.3

    def test_calculate_text_similarity_different(self, analyzer):
        text1 = "负责电商平台的接口测试和UI自动化测试"
        text2 = "负责财务报表的编制和税务申报工作"
        
        score = analyzer.calculate_text_similarity(text1, text2)
        
        assert score < 0.3

    def test_get_skill_category(self, analyzer):
        category = analyzer.get_skill_category("接口测试")
        
        assert category in ["测试类型", "其他技能"]

    def test_get_skill_category_synonym(self, analyzer):
        cat1 = analyzer.get_skill_category("接口测试")
        cat2 = analyzer.get_skill_category("API测试")
        
        assert cat1 == cat2

    def test_find_matching_keywords(self, analyzer):
        resume_texts = [
            "负责电商平台的接口测试，使用Postman进行API测试",
            "搭建Selenium自动化测试框架"
        ]
        job_keywords = ["电商平台", "接口测试", "Selenium", "Appium"]
        
        result = analyzer.find_matching_keywords(resume_texts, job_keywords)
        
        assert len(result["matched"]) >= 2
        assert len(result["unmatched"]) >= 1

    def test_case_insensitive_match(self, analyzer):
        cat1, found1 = analyzer.get_synonym_category("PYTHON")
        cat2, found2 = analyzer.get_synonym_category("python")
        
        assert found1 is True
        assert found2 is True
        assert cat1 == cat2

    def test_selenium_and_webdriver_synonym(self, analyzer):
        cat1, _ = analyzer.get_synonym_category("Selenium")
        cat2, _ = analyzer.get_synonym_category("WebDriver")
        
        assert cat1 == cat2

    def test_jmeter_synonym(self, analyzer):
        cat1, _ = analyzer.get_synonym_category("Jmeter")
        cat2, _ = analyzer.get_synonym_category("jmeter")
        cat3, _ = analyzer.get_synonym_category("JMeter")
        
        assert cat1 == cat2 == cat3
