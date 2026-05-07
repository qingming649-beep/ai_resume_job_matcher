import argparse
import json
import sys
from typing import List, Dict
from pathlib import Path

from .models import Resume, JobRequirement, ProjectExperience, WorkExperience
from .matcher import JobMatcher
from .semantic import SemanticAnalyzer


def load_resume_from_dict(data: Dict) -> Resume:
    work_experiences = []
    for we_data in data.get("work_experience", []):
        projects = []
        for p_data in we_data.get("projects", []):
            projects.append(ProjectExperience(
                name=p_data.get("name", ""),
                description=p_data.get("description", ""),
                technologies=p_data.get("technologies", []),
                role=p_data.get("role", ""),
                duration=p_data.get("duration", "")
            ))
        work_experiences.append(WorkExperience(
            company=we_data.get("company", ""),
            position=we_data.get("position", ""),
            duration=we_data.get("duration", ""),
            description=we_data.get("description", ""),
            projects=projects
        ))
    
    project_experiences = []
    for p_data in data.get("project_experience", []):
        project_experiences.append(ProjectExperience(
            name=p_data.get("name", ""),
            description=p_data.get("description", ""),
            technologies=p_data.get("technologies", []),
            role=p_data.get("role", ""),
            duration=p_data.get("duration", "")
        ))
    
    return Resume(
        name=data.get("name", "候选人"),
        skills=data.get("skills", []),
        work_experience=work_experiences,
        project_experience=project_experiences,
        education_level=data.get("education_level", "本科"),
        years_of_experience=data.get("years_of_experience", 0),
        education_major=data.get("education_major", "")
    )


def load_jobs_from_list(data: List[Dict]) -> List[JobRequirement]:
    jobs = []
    for job_data in data:
        jobs.append(JobRequirement(
            job_title=job_data.get("job_title", ""),
            skill_requirements=job_data.get("skill_requirements", []),
            experience_requirement=job_data.get("experience_requirement", 0),
            project_keywords=job_data.get("project_keywords", []),
            education_requirement=job_data.get("education_requirement", "本科"),
            bonus_items=job_data.get("bonus_items", []),
            responsibility_description=job_data.get("responsibility_description", ""),
            mandatory_skills=job_data.get("mandatory_skills", []),
            preferred_skills=job_data.get("preferred_skills", [])
        ))
    return jobs


def format_result(result, rank: int) -> str:
    lines = []
    lines.append("=" * 60)
    lines.append(f"【第 {rank} 名】{result.job_title}")
    lines.append(f"综合匹配分数：{result.total_score * 100:.1f} 分")
    lines.append("-" * 60)
    
    lines.append("\n【各维度得分】")
    lines.append(f"  技能匹配：{result.skill_match_score * 100:.1f} 分")
    lines.append(f"  经验匹配：{result.experience_match_score * 100:.1f} 分")
    lines.append(f"  项目匹配：{result.project_match_score * 100:.1f} 分")
    lines.append(f"  学历匹配：{result.education_match_score * 100:.1f} 分")
    lines.append(f"  加分项：{result.bonus_score * 100:.1f} 分")
    
    lines.append("\n【匹配理由】")
    for reason in result.match_reasons:
        if reason.details:
            lines.append(f"\n  [{reason.category}] （得分：{reason.score * 100:.1f}）")
            for detail in reason.details:
                lines.append(f"    {detail}")
    
    if result.skill_gaps:
        lines.append("\n【技能缺口】")
        for gap in result.skill_gaps:
            lines.append(f"\n  • {gap.skill}")
            lines.append(f"    类别：{gap.category} | 重要性：{gap.importance}")
            lines.append(f"    建议：{gap.suggestion}")
    
    if result.improvement_suggestions:
        lines.append("\n【改进建议】")
        for i, suggestion in enumerate(result.improvement_suggestions, 1):
            lines.append(f"  {i}. {suggestion}")
    
    if result.resume_modification_suggestions:
        lines.append("\n【简历修改建议】")
        for i, suggestion in enumerate(result.resume_modification_suggestions, 1):
            lines.append(f"  {i}. {suggestion}")
    
    lines.append("=" * 60)
    return "\n".join(lines)


def get_sample_resume() -> Dict:
    return {
        "name": "张三",
        "skills": [
            "接口测试",
            "Selenium",
            "Python",
            "自动化测试",
            "Postman",
            "SQL",
            "Git",
            "Linux",
            "Jmeter"
        ],
        "years_of_experience": 3.5,
        "education_level": "本科",
        "education_major": "计算机科学与技术",
        "work_experience": [
            {
                "company": "某科技有限公司",
                "position": "中级测试工程师",
                "duration": "2021.06 - 至今",
                "description": "负责Web系统和接口的测试工作，参与测试用例设计和自动化测试框架搭建",
                "projects": [
                    {
                        "name": "电商平台系统",
                        "description": "负责电商平台的接口测试和UI自动化测试，使用Selenium和Python编写测试脚本",
                        "technologies": ["Selenium", "Python", "Postman", "MySQL"],
                        "role": "测试负责人",
                        "duration": "2022.03 - 2023.06"
                    },
                    {
                        "name": "用户管理系统",
                        "description": "负责用户模块的API测试和性能测试，使用Jmeter进行压力测试",
                        "technologies": ["Jmeter", "Postman", "SQL"],
                        "role": "测试工程师",
                        "duration": "2021.06 - 2022.02"
                    }
                ]
            }
        ],
        "project_experience": [
            {
                "name": "接口自动化测试框架",
                "description": "基于Python + requests + pytest搭建接口自动化测试框架，支持参数化和数据驱动",
                "technologies": ["Python", "requests", "pytest", "Allure"],
                "role": "主要开发者",
                "duration": "2022.09 - 2023.01"
            }
        ]
    }


def get_sample_jobs() -> List[Dict]:
    return [
        {
            "job_title": "高级自动化测试工程师",
            "skill_requirements": [
                "自动化测试",
                "Selenium",
                "Appium",
                "Python",
                "接口测试",
                "Postman",
                "SQL",
                "Git"
            ],
            "mandatory_skills": [
                "自动化测试",
                "Python",
                "接口测试"
            ],
            "preferred_skills": [
                "Selenium",
                "Appium",
                "测试脚本开发"
            ],
            "experience_requirement": 3.0,
            "project_keywords": [
                "电商平台",
                "自动化框架",
                "接口自动化",
                "UI自动化"
            ],
            "education_requirement": "本科",
            "bonus_items": [
                "Jmeter",
                "性能测试",
                "Docker",
                "CI/CD"
            ],
            "responsibility_description": "负责公司产品的自动化测试工作，搭建和维护自动化测试框架，编写测试脚本，参与需求评审和测试计划制定"
        },
        {
            "job_title": "接口测试工程师",
            "skill_requirements": [
                "API测试",
                "Postman",
                "Python",
                "数据库",
                "Git",
                "Linux"
            ],
            "mandatory_skills": [
                "接口测试",
                "Postman",
                "SQL"
            ],
            "preferred_skills": [
                "Python",
                "接口自动化测试"
            ],
            "experience_requirement": 2.0,
            "project_keywords": [
                "API测试",
                "后端接口",
                "微服务",
                "HTTP接口"
            ],
            "education_requirement": "本科",
            "bonus_items": [
                "Jmeter",
                "性能测试",
                "自动化测试"
            ],
            "responsibility_description": "负责后端接口的测试工作，设计和执行测试用例，进行接口功能测试、接口性能测试和接口安全测试"
        },
        {
            "job_title": "移动端测试工程师",
            "skill_requirements": [
                "APP测试",
                "Appium",
                "移动端测试",
                "Python",
                "UI测试",
                "兼容性测试"
            ],
            "mandatory_skills": [
                "移动端测试",
                "APP测试"
            ],
            "preferred_skills": [
                "Appium",
                "自动化测试"
            ],
            "experience_requirement": 2.0,
            "project_keywords": [
                "移动应用",
                "安卓测试",
                "iOS测试",
                "APP功能测试"
            ],
            "education_requirement": "本科",
            "bonus_items": [
                "性能测试",
                "埋点测试",
                "弱网测试"
            ],
            "responsibility_description": "负责移动端APP的测试工作，包括功能测试、兼容性测试、性能测试等，保证APP质量"
        },
        {
            "job_title": "性能测试工程师",
            "skill_requirements": [
                "性能测试",
                "Jmeter",
                "LoadRunner",
                "压力测试",
                "性能调优",
                "SQL",
                "Linux"
            ],
            "mandatory_skills": [
                "性能测试",
                "Jmeter"
            ],
            "preferred_skills": [
                "性能调优",
                "压力测试"
            ],
            "experience_requirement": 3.0,
            "project_keywords": [
                "性能测试",
                "系统性能",
                "负载测试",
                "并发测试"
            ],
            "education_requirement": "本科",
            "bonus_items": [
                "监控工具",
                "自动化性能测试",
                "数据库优化"
            ],
            "responsibility_description": "负责系统性能测试工作，制定性能测试方案，执行性能测试，分析性能瓶颈并提出优化建议"
        }
    ]


def main():
    parser = argparse.ArgumentParser(
        description="简历与岗位匹配分析工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  # 使用样例数据
  python -m resume_job_matcher --sample
  
  # 使用自定义JSON文件
  python -m resume_job_matcher --resume resume.json --jobs jobs.json
  
  # 输出到文件
  python -m resume_job_matcher --sample --output result.txt
        """
    )
    
    parser.add_argument(
        "--sample",
        action="store_true",
        help="使用内置样例数据进行匹配"
    )
    parser.add_argument(
        "--resume",
        type=str,
        help="简历数据JSON文件路径"
    )
    parser.add_argument(
        "--jobs",
        type=str,
        help="岗位数据JSON文件路径"
    )
    parser.add_argument(
        "--output",
        type=str,
        help="输出结果到指定文件"
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="显示详细信息"
    )
    
    args = parser.parse_args()
    
    if args.sample:
        resume_dict = get_sample_resume()
        jobs_list = get_sample_jobs()
    elif args.resume and args.jobs:
        with open(args.resume, "r", encoding="utf-8") as f:
            resume_dict = json.load(f)
        with open(args.jobs, "r", encoding="utf-8") as f:
            jobs_list = json.load(f)
    else:
        print("请使用 --sample 参数使用样例数据，或提供 --resume 和 --jobs 参数指定数据文件")
        parser.print_help()
        sys.exit(1)
    
    resume = load_resume_from_dict(resume_dict)
    jobs = load_jobs_from_list(jobs_list)
    
    print(f"\n正在分析简历：{resume.name}")
    print(f"共 {len(jobs)} 个岗位待匹配...\n")
    
    matcher = JobMatcher()
    results = matcher.match(resume, jobs)
    
    output_lines = []
    output_lines.append("=" * 60)
    output_lines.append("              简历与岗位匹配分析报告")
    output_lines.append("=" * 60)
    output_lines.append(f"\n候选人：{resume.name}")
    output_lines.append(f"工作年限：{resume.years_of_experience} 年")
    output_lines.append(f"学历：{resume.education_level}")
    output_lines.append(f"匹配岗位数：{len(results)} 个")
    
    output_lines.append("\n" + "=" * 60)
    output_lines.append("【岗位推荐排名】")
    output_lines.append("-" * 60)
    for i, result in enumerate(results, 1):
        output_lines.append(f"{i}. {result.job_title} - {result.total_score * 100:.1f} 分")
    
    for i, result in enumerate(results, 1):
        output_lines.append("\n" + format_result(result, i))
    
    final_output = "\n".join(output_lines)
    
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(final_output)
        print(f"结果已保存到：{args.output}")
    else:
        print(final_output)
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
