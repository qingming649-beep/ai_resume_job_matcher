from typing import List, Dict, Tuple
from .models import (
    Resume, JobRequirement, MatchResult, MatchReason, SkillGap,
    EducationLevel, WeightTemplate, JobCategory, ActionCategory
)
from .semantic import SemanticAnalyzer


class JobMatcher:
    def __init__(self, semantic_analyzer: SemanticAnalyzer = None):
        self.semantic = semantic_analyzer or SemanticAnalyzer()
        
        self.default_weights = {
            "skill": 0.35,
            "experience": 0.20,
            "project": 0.20,
            "education": 0.15,
            "bonus": 0.10,
        }
        
        self.weights = self.default_weights
        
        self.hard_skill_penalty = 0.3
        self.hard_skill_penalty_config = {
            "base_penalty": 0.3,
            "per_missing_penalty": 0.15,
            "max_penalty_ratio": 0.6,
            "bonus_cap": 0.05,
        }
        
        self.project_match_config = {
            "keyword_weight": 0.4,
            "action_weight": 0.6,
        }

    def match(self, resume: Resume, jobs: List[JobRequirement]) -> List[MatchResult]:
        results = []
        for job in jobs:
            result = self._match_single_job(resume, job)
            results.append(result)
        
        results.sort(key=lambda x: x.total_score, reverse=True)
        return results

    def _match_single_job(self, resume: Resume, job: JobRequirement) -> MatchResult:
        weight_template = job.get_weight_template()
        
        skill_result = self._calculate_skill_match(resume, job, weight_template)
        experience_result = self._calculate_experience_match(resume, job)
        project_result = self._calculate_project_match(resume, job, weight_template)
        education_result = self._calculate_education_match(resume, job)
        bonus_result = self._calculate_bonus_match(resume, job)
        
        total_score = self._calculate_total_score_with_penalty(
            skill_result,
            experience_result,
            project_result,
            education_result,
            bonus_result,
            weight_template
        )
        
        match_reasons = self._build_match_reasons(
            skill_result, experience_result, project_result,
            education_result, bonus_result
        )
        
        skill_gaps = self._build_skill_gaps(skill_result, job)
        
        improvement_suggestions = self._build_improvement_suggestions(
            skill_result, experience_result, project_result,
            education_result, job
        )
        
        resume_modification_suggestions = self._build_resume_modifications(
            skill_result, project_result, job
        )
        
        return MatchResult(
            job_title=job.job_title,
            total_score=round(total_score, 2),
            skill_match_score=round(skill_result["score"], 2),
            experience_match_score=round(experience_result["score"], 2),
            project_match_score=round(project_result["score"], 2),
            education_match_score=round(education_result["score"], 2),
            bonus_score=round(bonus_result["score"], 2),
            match_reasons=match_reasons,
            skill_gaps=skill_gaps,
            improvement_suggestions=improvement_suggestions,
            resume_modification_suggestions=resume_modification_suggestions
        )

    def _calculate_skill_match(
        self, 
        resume: Resume, 
        job: JobRequirement,
        weight_template: WeightTemplate = None
    ) -> Dict:
        if weight_template is None:
            weight_template = WeightTemplate.general()
        
        all_skills = resume.all_skills
        
        mandatory_skills = job.mandatory_skills if job.mandatory_skills else []
        preferred_skills = job.preferred_skills if job.preferred_skills else []
        all_job_skills = job.skill_requirements
        
        mandatory_match = self.semantic.match_skills(all_skills, mandatory_skills) if mandatory_skills else {"matched": [], "partial_matches": [], "unmatched": [], "matched_categories": []}
        
        preferred_match = self.semantic.match_skills(all_skills, preferred_skills) if preferred_skills else {"matched": [], "partial_matches": [], "unmatched": [], "matched_categories": []}
        
        all_skills_match = self.semantic.match_skills(all_skills, all_job_skills)
        
        def apply_category_weight(matches: List[Dict], template: WeightTemplate) -> float:
            if not matches:
                return 0.0
            
            total_weight = 0.0
            matched_weight = 0.0
            
            for match in matches:
                job_skill = match.get("job_skill", match.get("skill", ""))
                category = self.semantic.get_skill_category(job_skill)
                weight = template.skill_category_weights.get(category, 1.0)
                
                match_score = match.get("score", 0.5)
                total_weight += weight
                matched_weight += weight * match_score
            
            if total_weight == 0:
                return 0.0
            return matched_weight / total_weight
        
        total_mandatory = len(mandatory_skills) if mandatory_skills else 0
        total_preferred = len(preferred_skills) if preferred_skills else 0
        total_job_skills = len(all_job_skills)
        
        mandatory_hits = len(mandatory_match["matched"]) + len(mandatory_match["partial_matches"])
        preferred_hits = len(preferred_match["matched"]) + len(preferred_match["partial_matches"])
        all_skills_hits = len(all_skills_match["matched"]) + len(all_skills_match["partial_matches"])
        
        mandatory_weighted_score = apply_category_weight(
            mandatory_match["matched"] + mandatory_match["partial_matches"],
            weight_template
        )
        
        preferred_weighted_score = apply_category_weight(
            preferred_match["matched"] + preferred_match["partial_matches"],
            weight_template
        )
        
        all_weighted_score = apply_category_weight(
            all_skills_match["matched"] + all_skills_match["partial_matches"],
            weight_template
        )
        
        score = 0.0
        hard_skills_missing = total_mandatory - mandatory_hits if total_mandatory > 0 else 0
        
        if total_mandatory > 0:
            base_mandatory_score = mandatory_hits / total_mandatory
            adjusted_mandatory_score = (base_mandatory_score + mandatory_weighted_score) / 2
            score += adjusted_mandatory_score * 0.6
        else:
            hard_skills_missing = 0
        
        if total_preferred > 0:
            base_preferred_score = preferred_hits / total_preferred
            adjusted_preferred_score = (base_preferred_score + preferred_weighted_score) / 2
            score += adjusted_preferred_score * 0.2
        
        if total_job_skills > 0:
            base_all_score = all_skills_hits / total_job_skills if total_job_skills > 0 else 0
            adjusted_all_score = (base_all_score + all_weighted_score) / 2
            if total_mandatory == 0 and total_preferred == 0:
                score = adjusted_all_score
            else:
                score += adjusted_all_score * 0.2
        
        score = min(score, 1.0)
        
        return {
            "score": score,
            "mandatory_match": mandatory_match,
            "preferred_match": preferred_match,
            "all_skills_match": all_skills_match,
            "hard_skills_missing": hard_skills_missing,
            "total_mandatory": total_mandatory,
            "mandatory_weighted_score": mandatory_weighted_score,
        }

    def _calculate_experience_match(self, resume: Resume, job: JobRequirement) -> Dict:
        required = job.experience_requirement
        actual = resume.years_of_experience
        
        score = 0.0
        match_type = ""
        
        if actual >= required:
            excess = actual - required
            bonus = min(excess * 0.05, 0.1)
            score = 1.0 + bonus
            score = min(score, 1.0)
            match_type = "经验满足或超过要求"
        elif actual >= required * 0.8:
            score = 0.8
            match_type = "经验接近要求"
        elif actual >= required * 0.5:
            score = 0.5
            match_type = "经验不足但有一定基础"
        else:
            score = 0.2
            match_type = "经验差距较大"
        
        return {
            "score": score,
            "match_type": match_type,
            "required": required,
            "actual": actual
        }

    def _calculate_project_match(
        self, 
        resume: Resume, 
        job: JobRequirement,
        weight_template: WeightTemplate = None
    ) -> Dict:
        if weight_template is None:
            weight_template = WeightTemplate.general()
        
        project_keywords = job.project_keywords
        required_actions = job.required_actions if job.required_actions else []
        resume_project_texts = resume.all_project_keywords
        
        keyword_score = 0.0
        keyword_matched = []
        keyword_unmatched = []
        
        if project_keywords:
            keyword_match = self.semantic.find_matching_keywords(
                resume_project_texts, project_keywords
            )
            total = len(project_keywords)
            matched = len(keyword_match["matched"])
            keyword_score = matched / total if total > 0 else 0.8
            keyword_matched = keyword_match["matched"]
            keyword_unmatched = keyword_match["unmatched"]
        else:
            keyword_score = 0.8
        
        action_score = 0.0
        action_matched = []
        action_unmatched = []
        action_category_scores = {}
        
        if required_actions:
            action_match = self.semantic.match_project_actions(
                resume_project_texts,
                required_actions,
                weight_template.action_category_weights
            )
            action_score = action_match["score"]
            action_matched = action_match["matched"]
            action_unmatched = action_match["unmatched"]
            action_category_scores = action_match.get("action_category_scores", {})
        else:
            action_score = 0.8
        
        config = self.project_match_config
        final_score = (
            keyword_score * config["keyword_weight"] +
            action_score * config["action_weight"]
        )
        
        return {
            "score": final_score,
            "keyword_score": keyword_score,
            "action_score": action_score,
            "keyword_matched": keyword_matched,
            "keyword_unmatched": keyword_unmatched,
            "action_matched": action_matched,
            "action_unmatched": action_unmatched,
            "action_category_scores": action_category_scores,
            "matched": keyword_matched,
            "unmatched": keyword_unmatched,
        }

    def _calculate_education_match(self, resume: Resume, job: JobRequirement) -> Dict:
        required_level = EducationLevel.from_string(job.education_requirement)
        actual_level = EducationLevel.from_string(resume.education_level)
        
        comparison = actual_level.compare(required_level)
        
        score = 0.0
        match_type = ""
        
        if comparison >= 0:
            excess = comparison
            if excess > 0:
                bonus = min(excess * 0.05, 0.1)
                score = 1.0 + bonus
                score = min(score, 1.0)
            else:
                score = 1.0
            match_type = "学历满足或超过要求"
        elif comparison == -1:
            score = 0.6
            match_type = "学历略低于要求"
        else:
            score = 0.3
            match_type = "学历差距较大"
        
        return {
            "score": score,
            "match_type": match_type,
            "required": required_level.value,
            "actual": actual_level.value
        }

    def _calculate_bonus_match(self, resume: Resume, job: JobRequirement) -> Dict:
        bonus_items = job.bonus_items
        if not bonus_items:
            return {
                "score": 0.0,
                "matched": [],
                "unmatched": []
            }
        
        all_skills = resume.all_skills
        all_project_texts = resume.all_project_keywords
        all_texts = all_skills + all_project_texts
        
        bonus_match = self.semantic.match_skills(all_texts, bonus_items)
        
        total = len(bonus_items)
        matched = len(bonus_match["matched"]) + len(bonus_match["partial_matches"])
        
        if total == 0:
            score = 0.0
        else:
            score = min(matched / total, 1.0)
        
        return {
            "score": score,
            "matched": bonus_match["matched"] + bonus_match["partial_matches"],
            "unmatched": bonus_match["unmatched"],
            "total": total,
            "matched_count": matched
        }

    def _calculate_total_score_with_penalty(
        self,
        skill_result: Dict,
        experience_result: Dict,
        project_result: Dict,
        education_result: Dict,
        bonus_result: Dict,
        weight_template: WeightTemplate
    ) -> float:
        weights = {
            "skill": weight_template.skill_weight,
            "experience": weight_template.experience_weight,
            "project": weight_template.project_weight,
            "education": weight_template.education_weight,
            "bonus": weight_template.bonus_weight,
        }
        
        base_score = (
            skill_result["score"] * weights["skill"] +
            experience_result["score"] * weights["experience"] +
            project_result["score"] * weights["project"] +
            education_result["score"] * weights["education"]
        )
        
        hard_skills_missing = skill_result.get("hard_skills_missing", 0)
        total_mandatory = skill_result.get("total_mandatory", 0)
        
        bonus_contribution = bonus_result["score"] * weights["bonus"]
        
        if hard_skills_missing > 0 and total_mandatory > 0:
            missing_ratio = hard_skills_missing / total_mandatory
            
            config = self.hard_skill_penalty_config
            
            penalty = (
                config["base_penalty"] +
                hard_skills_missing * config["per_missing_penalty"]
            )
            
            max_penalty = base_score * config["max_penalty_ratio"]
            penalty = min(penalty, max_penalty)
            
            capped_bonus = min(bonus_contribution, config["bonus_cap"])
            
            final_score = max(0.0, base_score - penalty + capped_bonus)
        else:
            final_score = base_score + bonus_contribution
        
        return min(final_score, 1.0)

    def _calculate_total_score(
        self,
        skill_score: float,
        experience_score: float,
        project_score: float,
        education_score: float,
        bonus_score: float,
        hard_skills_missing: int
    ) -> float:
        base_score = (
            skill_score * self.weights["skill"] +
            experience_score * self.weights["experience"] +
            project_score * self.weights["project"] +
            education_score * self.weights["education"] +
            bonus_score * self.weights["bonus"]
        )
        
        if hard_skills_missing > 0:
            penalty = hard_skills_missing * self.hard_skill_penalty
            base_score = max(0.0, base_score - penalty * 0.1)
        
        return base_score

    def _build_match_reasons(
        self,
        skill_result: Dict,
        experience_result: Dict,
        project_result: Dict,
        education_result: Dict,
        bonus_result: Dict
    ) -> List[MatchReason]:
        reasons = []
        
        skill_details = []
        all_matched = (
            skill_result["mandatory_match"]["matched"] +
            skill_result["mandatory_match"]["partial_matches"] +
            skill_result["preferred_match"]["matched"] +
            skill_result["preferred_match"]["partial_matches"] +
            skill_result["all_skills_match"]["matched"] +
            skill_result["all_skills_match"]["partial_matches"]
        )
        
        seen_skills = set()
        for match in all_matched:
            job_skill = match.get("job_skill", match.get("skill", ""))
            if job_skill and job_skill not in seen_skills:
                seen_skills.add(job_skill)
                match_type = match.get("match_type", "exact")
                if match_type == "semantic":
                    skill_details.append(f"✓ {job_skill}（语义匹配：{match.get('resume_skill', 'N/A')}）")
                else:
                    skill_details.append(f"✓ {job_skill}")
        
        if skill_details:
            reasons.append(MatchReason(
                category="技能匹配",
                details=skill_details[:10],
                score=skill_result["score"]
            ))
        
        exp_details = [
            f"要求：{experience_result['required']}年，实际：{experience_result['actual']}年",
            experience_result["match_type"]
        ]
        reasons.append(MatchReason(
            category="经验匹配",
            details=exp_details,
            score=experience_result["score"]
        ))
        
        proj_details = []
        
        if project_result.get("keyword_matched"):
            proj_details.append("【关键词匹配】")
            for match in project_result["keyword_matched"][:5]:
                proj_details.append(f"  ✓ {match['job_keyword']}")
        
        if project_result.get("action_matched"):
            proj_details.append("【动作匹配】")
            for match in project_result["action_matched"][:5]:
                category = match.get("category", "")
                if category:
                    proj_details.append(f"  ✓ {match['job_action']}（{category}）")
                else:
                    proj_details.append(f"  ✓ {match['job_action']}")
        
        if project_result.get("action_category_scores"):
            action_scores = project_result["action_category_scores"]
            if action_scores:
                proj_details.append("【动作类别得分】")
                for category, score in sorted(action_scores.items(), key=lambda x: -x[1])[:3]:
                    if score > 0:
                        proj_details.append(f"  {category}: {score * 100:.0f}%")
        
        if proj_details:
            reasons.append(MatchReason(
                category="项目经验匹配",
                details=proj_details,
                score=project_result["score"]
            ))
        
        edu_details = [
            f"要求：{education_result['required']}，实际：{education_result['actual']}",
            education_result["match_type"]
        ]
        reasons.append(MatchReason(
            category="学历匹配",
            details=edu_details,
            score=education_result["score"]
        ))
        
        if bonus_result.get("matched"):
            bonus_details = []
            for match in bonus_result["matched"][:5]:
                bonus_details.append(f"★ {match.get('job_skill', match.get('skill', 'N/A'))}")
            reasons.append(MatchReason(
                category="加分项",
                details=bonus_details,
                score=bonus_result["score"]
            ))
        
        hard_skills_missing = skill_result.get("hard_skills_missing", 0)
        if hard_skills_missing > 0:
            penalty_details = [
                f"⚠️ 硬性技能缺失 {hard_skills_missing} 项，已应用惩罚",
                f"   注：硬性技能缺失时，加分项作用受限"
            ]
            reasons.append(MatchReason(
                category="惩罚说明",
                details=penalty_details,
                score=0.0
            ))
        
        return reasons

    def _build_skill_gaps(self, skill_result: Dict, job: JobRequirement) -> List[SkillGap]:
        gaps = []
        
        mandatory_unmatched = skill_result["mandatory_match"]["unmatched"]
        for gap in mandatory_unmatched:
            skill = gap.get("skill", "N/A")
            gaps.append(SkillGap(
                skill=skill,
                category=self.semantic.get_skill_category(skill),
                importance="硬性要求",
                suggestion=f"建议学习或补充{skill}相关经验（硬性缺失，影响较大）"
            ))
        
        preferred_unmatched = skill_result["preferred_match"]["unmatched"]
        for gap in preferred_unmatched:
            skill = gap.get("skill", "N/A")
            gaps.append(SkillGap(
                skill=skill,
                category=self.semantic.get_skill_category(skill),
                importance="优先要求",
                suggestion=f"建议补充{skill}相关经验，可提高竞争力"
            ))
        
        all_unmatched = skill_result["all_skills_match"]["unmatched"]
        for gap in all_unmatched:
            skill = gap.get("skill", "N/A")
            is_mandatory = any(g.get("skill") == skill for g in mandatory_unmatched)
            is_preferred = any(g.get("skill") == skill for g in preferred_unmatched)
            if not is_mandatory and not is_preferred:
                gaps.append(SkillGap(
                    skill=skill,
                    category=self.semantic.get_skill_category(skill),
                    importance="一般要求",
                    suggestion=f"了解{skill}相关知识会有帮助"
                ))
        
        return gaps

    def _build_improvement_suggestions(
        self,
        skill_result: Dict,
        experience_result: Dict,
        project_result: Dict,
        education_result: Dict,
        job: JobRequirement
    ) -> List[str]:
        suggestions = []
        
        mandatory_missing = len(skill_result["mandatory_match"]["unmatched"])
        if mandatory_missing > 0:
            missing_skills = [g.get("skill", "") for g in skill_result["mandatory_match"]["unmatched"]]
            suggestions.append(
                f"【高优先级】硬性技能缺口：{', '.join(missing_skills)}。"
                f"这些是岗位必需技能，缺失会严重影响匹配度，建议优先学习。"
            )
        
        preferred_missing = len(skill_result["preferred_match"]["unmatched"])
        if preferred_missing > 0:
            missing_skills = [g.get("skill", "") for g in skill_result["preferred_match"]["unmatched"]]
            suggestions.append(
                f"【中优先级】优先技能缺口：{', '.join(missing_skills)}。"
                f"补充这些技能可显著提高竞争力。"
            )
        
        if experience_result["score"] < 0.8:
            suggestions.append(
                f"经验要求：需要{experience_result['required']}年，目前{experience_result['actual']}年。"
                f"建议在简历中突出相关项目经验以弥补经验差距，"
                f"或详细描述在较短时间内取得的突出成果。"
            )
        
        action_unmatched = project_result.get("action_unmatched", [])
        if action_unmatched:
            suggestions.append(
                f"项目动作缺口：{', '.join(action_unmatched[:3])}。"
                f"建议在项目描述中补充这些类型的工作内容描述。"
            )
        
        keyword_unmatched = project_result.get("keyword_unmatched", [])
        if keyword_unmatched:
            suggestions.append(
                f"项目关键词缺口：{', '.join(keyword_unmatched[:3])}。"
                f"建议在项目描述中融入这些关键词。"
            )
        
        if education_result["score"] < 0.8:
            suggestions.append(
                f"学历要求：需要{education_result['required']}，目前{education_result['actual']}。"
                f"建议通过丰富的项目经验、技能证书和突出成果来弥补学历差距。"
            )
        
        return suggestions

    def _build_resume_modifications(
        self,
        skill_result: Dict,
        project_result: Dict,
        job: JobRequirement
    ) -> List[str]:
        modifications = []
        
        all_matched = (
            skill_result["mandatory_match"]["matched"] +
            skill_result["mandatory_match"]["partial_matches"]
        )
        
        semantic_matches = [m for m in all_matched if m.get("match_type") == "semantic"]
        if semantic_matches:
            for match in semantic_matches[:3]:
                job_skill = match.get("job_skill", "N/A")
                resume_skill = match.get("resume_skill", "N/A")
                modifications.append(
                    f"建议将简历中的「{resume_skill}」表述调整为「{job_skill}」，"
                    f"或在简历中明确提到「{job_skill}」相关经验。"
                    f"（语义匹配已识别相似性，调整表述可提高匹配度）"
                )
        
        mandatory_missing = skill_result["mandatory_match"]["unmatched"]
        if mandatory_missing:
            for gap in mandatory_missing[:3]:
                skill = gap.get("skill", "N/A")
                modifications.append(
                    f"【重要】如果有{skill}相关经验，建议在简历中突出展示；"
                    f"如果没有，建议尽快学习并补充相关项目经验。"
                    f"（硬性技能缺失会严重影响匹配分数）"
                )
        
        action_matched = project_result.get("action_matched", [])
        action_unmatched = project_result.get("action_unmatched", [])
        
        if action_matched:
            matched_actions = [m.get("job_action", "") for m in action_matched[:2]]
            if matched_actions:
                modifications.append(
                    f"建议在项目描述中强化这些动作的描述：{', '.join(matched_actions)}。"
                    f"例如：详细说明如何「{matched_actions[0] if matched_actions else '执行相关工作'}」。"
                )
        
        if action_unmatched:
            modifications.append(
                f"建议在项目经验中补充以下类型的工作描述：{', '.join(action_unmatched[:3])}。"
                f"这些是岗位看重的工作内容。"
            )
        
        keyword_unmatched = project_result.get("keyword_unmatched", [])
        if keyword_unmatched:
            unmatched_str = "、".join(keyword_unmatched[:3])
            modifications.append(
                f"建议在项目描述中融入「{unmatched_str}」等关键词，"
                f"例如：在项目职责或技术栈中添加相关描述。"
            )
        
        if job.responsibility_description:
            modifications.append(
                f"建议参考岗位JD中的职责描述，调整简历中工作经验的表述方式，"
                f"使其更贴近岗位需求。重点关注动作动词和技术关键词的匹配。"
            )
        
        return modifications
