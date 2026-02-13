"""
AAC&U VALUE Rubric Definitions
"""

RUBRIC_LIBRARY = {
    "critical_thinking": {
        "name": "Critical Thinking",
        "description": "Analysis, evaluation, and reasoning quality",
        "sub_skills": {
            "explanation_of_issues": {
                "L1": "Issue/problem is stated without clarification or description",
                "L2": "Issue/problem is stated but description leaves some terms undefined, ambiguities unexplored, boundaries undetermined",
                "L3": "Issue/problem is stated, described, and clarified so that understanding is not seriously impeded",
                "L4": "Issue/problem is stated clearly and comprehensively, delivering all relevant information necessary for full understanding"
            },
            "evidence": {
                "L1": "Information is taken from sources without interpretation/evaluation",
                "L2": "Information from sources is interpreted/evaluated but not thoroughly",
                "L3": "Information from sources is interpreted/evaluated with a questioning attitude",
                "L4": "Information is carefully evaluated, distinguished between reliable and unreliable sources"
            },
            "influence_of_context": {
                "L1": "Shows an emerging awareness of present assumptions (sometimes labels assertions as assumptions)",
                "L2": "Questions some assumptions. Identifies several relevant contexts when presenting a position",
                "L3": "Identifies own and others' assumptions and several relevant contexts when presenting a position",
                "L4": "Thoroughly analyzes own and others' assumptions and carefully evaluates the relevance of contexts when presenting a position"
            },
            "students_position": {
                "L1": "Specific position is stated, but is simplistic and obvious",
                "L2": "Specific position acknowledges different sides of an issue",
                "L3": "Specific position takes into account the complexities of an issue. Others' points of view are acknowledged",
                "L4": "Specific position is imaginative, taking into account the complexities of an issue. Limits of position are acknowledged. Others' points of view are synthesized"
            },
            "conclusions": {
                "L1": "Conclusion is inconsistently tied to some of the information discussed",
                "L2": "Conclusion is logically tied to information (because information is chosen to fit the desired conclusion)",
                "L3": "Conclusion is logically tied to a range of information, including opposing viewpoints",
                "L4": "Conclusions and related outcomes are logical and reflect student's informed evaluation and ability to place evidence and perspectives discussed in priority order"
            }
        }
    },
    "problem_solving": {
        "name": "Problem Solving",
        "description": "Problem framing, solution development, and implementation",
        "sub_skills": {
            "define_problem": {
                "L1": "Demonstrates a limited ability to identify the problem",
                "L2": "Demonstrates the ability to construct a basic problem statement with confusing or limited evidence of a question",
                "L3": "Demonstrates the ability to construct a problem statement with evidence of most relevant contextual factors",
                "L4": "Demonstrates the ability to construct a clear and insightful problem statement with evidence of all relevant contextual factors"
            },
            "identify_strategies": {
                "L1": "Only a single approach is considered and is used to address the problem",
                "L2": "Multiple approaches are considered but only one approach is used to address the problem",
                "L3": "Multiple approaches are considered and used to address the problem",
                "L4": "Multiple approaches are considered and used to address the problem. Approaches are prioritized to address the problem"
            },
            "propose_solutions": {
                "L1": "Proposes one solution which is difficult to evaluate",
                "L2": "Proposes one or more solutions that are simplistic or impractical",
                "L3": "Proposes one or more solutions that are feasible and relevant to the problem",
                "L4": "Proposes one or more solutions that are feasible, relevant, and have the potential for deep impact on the problem"
            },
            "evaluate_outcomes": {
                "L1": "Reviews results relative to the problem defined with little detail",
                "L2": "Reviews results relative to the problem defined with some consideration of need for further work",
                "L3": "Reviews results relative to the problem defined with some consideration of the need for further work and the nature of that work",
                "L4": "Reviews results relative to the problem defined with thorough and specific consideration of need for further work"
            }
        }
    },
    "creative_thinking": {
        "name": "Creative Thinking",
        "description": "Originality, innovation, and risk-taking in problem-solving",
        "sub_skills": {
            "acquiring_competencies": {
                "L1": "Identifies some techniques or methods in a particular field of study or other creative endeavor",
                "L2": "Demonstrates use of techniques or methods in a particular field of study or other creative endeavor",
                "L3": "Demonstrates use of techniques or methods in a particular field of study or other creative endeavor in new ways",
                "L4": "Demonstrates use of techniques or methods in a particular field of study or other creative endeavor in new ways to achieve an end goal"
            },
            "taking_risks": {
                "L1": "Stays strictly within the guidelines of the assignment",
                "L2": "Experiments with some of the guidelines of the assignment",
                "L3": "Explores some new directions or approaches to the assignment",
                "L4": "Actively seeks out and follows through on untested and potentially risky directions or approaches to the assignment"
            },
            "solving_problems": {
                "L1": "Recognizes existing creative solutions to problems",
                "L2": "Reformulates a collection of available ideas in the course of solving a problem",
                "L3": "Synthesizes ideas or solutions in novel ways",
                "L4": "Generates new ideas or solutions and pursues them with vigor"
            },
            "embracing_contradictions": {
                "L1": "Acknowledges the existence of contradictions, paradoxes, or multiple perspectives",
                "L2": "Explores contradictions, paradoxes, or multiple perspectives",
                "L3": "Integrates contradictions, paradoxes, or multiple perspectives into the process or product",
                "L4": "Meaningfully synthesizes contradictions, paradoxes, or multiple perspectives in developing a solution"
            }
        }
    },
    "inquiry_and_analysis": {
        "name": "Inquiry and Analysis",
        "description": "Research methodology, investigation, and systematic inquiry",
        "sub_skills": {
            "topic_selection": {
                "L1": "Identifies a topic that is too general or too narrow",
                "L2": "Identifies a topic that has a single, definitive answer",
                "L3": "Identifies a topic that has multiple answers or interpretations",
                "L4": "Identifies a creative, focused, and manageable topic that addresses potentially significant yet previously less-explored aspects"
            },
            "existing_knowledge": {
                "L1": "Presents information from sources with little or no interpretation/evaluation",
                "L2": "Presents information from sources with some interpretation/evaluation, but not enough to develop a coherent analysis",
                "L3": "Presents information from sources with sufficient interpretation/evaluation to develop a coherent analysis",
                "L4": "Presents information from sources with sufficient interpretation/evaluation to develop a comprehensive analysis or synthesis"
            },
            "design_process": {
                "L1": "Identifies basic questions related to the topic",
                "L2": "Identifies questions that are answerable through investigation",
                "L3": "Identifies focused questions that are answerable through investigation and analysis",
                "L4": "Identifies focused and manageable questions that are answerable through investigation and analysis, and addresses the relationship between those questions"
            },
            "analysis": {
                "L1": "States a conclusion that is a logical fallacy or oversimplification",
                "L2": "States a conclusion that is supported by inquiry findings",
                "L3": "States a conclusion that is logically tied to inquiry findings",
                "L4": "States a conclusion that is a logical extrapolation from the inquiry findings"
            }
        }
    },
    "written_communication": {
        "name": "Written Communication",
        "description": "Clarity, organization, and effectiveness of written expression",
        "sub_skills": {
            "content_development": {
                "L1": "Uses appropriate and relevant content to explore ideas within the context of the discipline",
                "L2": "Uses appropriate, relevant, and compelling content to explore ideas within the context of the discipline",
                "L3": "Uses appropriate, relevant, and compelling content to illustrate mastery of the subject",
                "L4": "Uses appropriate, relevant, and compelling content to illustrate mastery of the subject, conveying understanding and shaping the whole work"
            },
            "genre_and_conventions": {
                "L1": "Demonstrates inconsistent use of important conventions particular to a specific discipline",
                "L2": "Follows expectations appropriate to a specific discipline for basic organization, content, and presentation",
                "L3": "Follows expectations appropriate to a specific discipline for basic organization, content, presentation, and stylistic choices",
                "L4": "Demonstrates detailed attention to and successful execution of a wide range of conventions particular to a specific discipline"
            },
            "context_and_purpose": {
                "L1": "Demonstrates minimal attention to context, audience, purpose, and to the assigned tasks",
                "L2": "Demonstrates awareness of context, audience, purpose, and to the assigned tasks",
                "L3": "Demonstrates adequate consideration of context, audience, and purpose and a clear focus on the assigned task",
                "L4": "Demonstrates a thorough understanding of context, audience, and purpose that is responsive to the assigned task and focuses all elements of the work"
            },
            "syntax_and_mechanics": {
                "L1": "Uses language that sometimes impedes meaning because of errors in usage",
                "L2": "Uses straightforward language that generally conveys meaning to readers",
                "L3": "Uses straightforward language that conveys meaning to readers with clarity",
                "L4": "Uses graceful language that skillfully communicates meaning to readers with clarity and fluency"
            }
        }
    },
    "quantitative_literacy": {
        "name": "Quantitative Literacy",
        "description": "Data analysis, numerical reasoning, and quantitative problem-solving",
        "sub_skills": {
            "interpretation": {
                "L1": "Provides somewhat accurate explanations of information presented in mathematical forms",
                "L2": "Provides accurate explanations of information presented in mathematical forms",
                "L3": "Provides accurate explanations of information presented in mathematical forms. Makes appropriate inferences",
                "L4": "Provides accurate explanations of information presented in mathematical forms. Makes appropriate inferences based on that information"
            },
            "representation": {
                "L1": "Attempts to express quantitative evidence in ways that are not fundamental to the argument",
                "L2": "Expresses quantitative evidence in ways that are fundamental to the argument",
                "L3": "Expresses quantitative evidence in ways that are fundamental to the argument and illuminating",
                "L4": "Expresses quantitative evidence in ways that are fundamental to the argument, illuminating, and clearly communicated"
            },
            "calculation": {
                "L1": "Attempts calculations attempted are unsuccessful, are not relevant, or are not attempted",
                "L2": "Calculations attempted are essentially successful and sufficiently comprehensive",
                "L3": "Calculations attempted are successful and sufficiently comprehensive to solve the problem",
                "L4": "Calculations attempted are successful and sufficiently comprehensive to solve the problem. Calculations are also presented elegantly"
            },
            "assumptions": {
                "L1": "Attempts to describe assumptions",
                "L2": "Explicitly describes assumptions and provides rationale for why they are applicable",
                "L3": "Explicitly describes assumptions and provides rationale for why they are applicable and reasonable",
                "L4": "Explicitly describes assumptions and provides rationale for why assumptions are applicable and reasonable. Acknowledges limitations of assumptions"
            }
        }
    },
    "information_literacy": {
        "name": "Information Literacy",
        "description": "Source evaluation, research skills, and information synthesis",
        "sub_skills": {
            "determine_extent": {
                "L1": "Identifies a topic that is too general or too narrow",
                "L2": "Identifies a topic that has a single, definitive answer",
                "L3": "Identifies a topic that has multiple answers or interpretations",
                "L4": "Identifies a creative, focused, and manageable topic that addresses potentially significant yet previously less-explored aspects"
            },
            "access_information": {
                "L1": "Accesses information using simple search strategies, retrieves information from limited sources",
                "L2": "Accesses information using variety of search strategies and some relevant information sources",
                "L3": "Accesses information using variety of search strategies and most relevant information sources",
                "L4": "Accesses information using effective, well-designed search strategies and most appropriate information sources"
            },
            "evaluate_information": {
                "L1": "Chooses a variety of information sources. Selects sources using basic criteria",
                "L2": "Chooses a variety of information sources appropriate to the scope and discipline. Selects sources using multiple criteria",
                "L3": "Chooses a variety of information sources appropriate to the scope and discipline. Selects sources after considering the importance of multiple criteria",
                "L4": "Chooses a variety of information sources appropriate to the scope and discipline. Selects sources using multiple criteria, and using advanced criteria"
            },
            "use_information": {
                "L1": "Uses information in ways that are limited in scope or depth",
                "L2": "Uses information to accomplish a specific purpose",
                "L3": "Uses information to accomplish a specific purpose, with clarity and depth",
                "L4": "Uses information to accomplish a specific purpose, with clarity, depth, and imagination"
            }
        }
    },
    "integrative_learning": {
        "name": "Integrative Learning",
        "description": "Synthesis across domains, interdisciplinary connections",
        "sub_skills": {
            "connections_to_experience": {
                "L1": "Identifies connections between life experiences and those academic texts and ideas perceived as similar and related to own interests",
                "L2": "Compares life experiences and academic knowledge to infer differences, as well as similarities, and acknowledge perspectives other than own",
                "L3": "Meaningfully synthesizes connections among experiences outside of the formal classroom to deepen understanding of fields of study and to broaden own points of view",
                "L4": "Meaningfully synthesizes connections among experiences outside of the formal classroom to deepen understanding of fields of study and to broaden own points of view. Effectively selects and develops examples"
            },
            "connections_to_discipline": {
                "L1": "Sees (makes) connections across disciplines, perspectives",
                "L2": "Sees (makes) connections across disciplines, perspectives, and is able to comprehend relationships",
                "L3": "Sees (makes) connections across disciplines, perspectives, and is able to comprehend relationships and explain their relevance",
                "L4": "Independently creates wholes out of multiple parts or draws conclusions by combining examples, facts, or theories from more than one field of study"
            },
            "transfer": {
                "L1": "Uses skills, abilities, theories, or methodologies gained in one situation in a new situation",
                "L2": "Uses skills, abilities, theories, or methodologies gained in one situation in a new situation to contribute to understanding of problems or issues",
                "L3": "Uses skills, abilities, theories, or methodologies gained in one situation in a new situation to contribute to understanding of problems or issues and make decisions",
                "L4": "Adapts and applies skills, abilities, theories, or methodologies gained in one situation to new situations to solve difficult problems or explore complex issues in original ways"
            },
            "reflection": {
                "L1": "Reviews prior learning (past experiences inside and outside of the classroom) in depth",
                "L2": "Reviews prior learning (past experiences inside and outside of the classroom) in depth, revealing significantly changed perspectives about educational and life experiences",
                "L3": "Reviews prior learning (past experiences inside and outside of the classroom) in depth to reveal significantly changed perspectives about educational and life experiences, which provide foundation for expanded knowledge",
                "L4": "Reviews prior learning in depth to reveal significantly changed perspectives about educational and life experiences, which provide foundation for expanded knowledge, growth, and maturity over time"
            }
        }
    }
}


def get_rubric(rubric_key: str) -> dict:
    """Get a specific rubric by key"""
    return RUBRIC_LIBRARY.get(rubric_key)


def get_all_rubrics() -> dict:
    """Get all rubrics"""
    return RUBRIC_LIBRARY


def get_rubric_names() -> list:
    """Get list of all rubric names"""
    return [rubric["name"] for rubric in RUBRIC_LIBRARY.values()]
