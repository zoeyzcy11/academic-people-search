#!/usr/bin/env python3
from __future__ import annotations

import json
import re
import sqlite3
from html import unescape
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import parse_qs, quote_plus, unquote, urlparse, urljoin
from urllib.request import Request, urlopen


BASE_DIR = Path(__file__).resolve().parents[1]
FRONTEND_DIR = BASE_DIR / "frontend"
DB_PATH = BASE_DIR / "backend" / "conf_link.db"


SEED_DATA: Dict[str, Any] = {
    "conferences": [
        {
            "id": "cvpr-2025",
            "name": "IEEE/CVF Conference on Computer Vision and Pattern Recognition",
            "acronym": "CVPR",
            "year": 2025,
            "field": "Computer Vision",
            "rank_label": "CCF-A",
            "official_url": "https://cvpr.thecvf.com/Conferences/2025/Organizers",
            "summary": "CVPR 2025 organizing committee seed, focused on publicly listed chairs and tutorial roles.",
        },
        {
            "id": "iclr-2025",
            "name": "International Conference on Learning Representations",
            "acronym": "ICLR",
            "year": 2025,
            "field": "Machine Learning",
            "rank_label": "CCF-A",
            "official_url": "https://iclr.cc/Conferences/2025/Committees",
            "summary": "ICLR 2025 committee seed with expanded organizing committee roles from the official committee page.",
        },
        {
            "id": "kdd-2025",
            "name": "ACM SIGKDD Conference on Knowledge Discovery and Data Mining",
            "acronym": "KDD",
            "year": 2025,
            "field": "Data Mining",
            "rank_label": "CCF-A",
            "official_url": "https://kdd2025.kdd.org/acm-kdd-2025-organizing-committee/",
            "summary": "KDD 2025 organizing committee seed, focused on general and research track chairs.",
        },
        {
            "id": "neurips-2025",
            "name": "Conference on Neural Information Processing Systems",
            "acronym": "NeurIPS",
            "year": 2025,
            "field": "Machine Learning",
            "rank_label": "CCF-A",
            "official_url": "https://neurips.cc/virtual/2025/organizers",
            "summary": "NeurIPS 2025 organizers seed, focused on publicly listed program chairs.",
        },
    ],
    "institutions": [
        {
            "id": "mit",
            "name": "Massachusetts Institute of Technology",
            "normalized_name": "massachusetts institute of technology",
            "country": "US",
            "homepage_url": "https://www.mit.edu/",
            "aliases": ["MIT"],
        },
        {
            "id": "kth",
            "name": "KTH Royal Institute of Technology",
            "normalized_name": "kth royal institute of technology",
            "country": "SE",
            "homepage_url": "https://www.kth.se/",
            "aliases": ["KTH"],
        },
        {
            "id": "ucla",
            "name": "University of California, Los Angeles",
            "normalized_name": "university of california los angeles",
            "country": "US",
            "homepage_url": "https://www.ucla.edu/",
            "aliases": ["UCLA", "University of California Los Angeles"],
        },
        {
            "id": "columbia",
            "name": "Columbia University",
            "normalized_name": "columbia university",
            "country": "US",
            "homepage_url": "https://www.columbia.edu/",
            "aliases": ["Columbia"],
        },
        {
            "id": "stanford",
            "name": "Stanford University",
            "normalized_name": "stanford university",
            "country": "US",
            "homepage_url": "https://www.stanford.edu/",
            "aliases": ["Stanford"],
        },
        {
            "id": "duke",
            "name": "Duke University",
            "normalized_name": "duke university",
            "country": "US",
            "homepage_url": "https://www.duke.edu/",
            "aliases": ["Duke"],
        },
        {
            "id": "caltech",
            "name": "California Institute of Technology",
            "normalized_name": "california institute of technology",
            "country": "US",
            "homepage_url": "https://www.caltech.edu/",
            "aliases": ["Caltech"],
        },
        {
            "id": "astar-i2r",
            "name": "A*STAR Institute for Infocomm Research",
            "normalized_name": "astar institute for infocomm research",
            "country": "SG",
            "homepage_url": "https://www.a-star.edu.sg/i2r",
            "aliases": ["A*STAR I2R", "Institute for Infocomm Research"],
        },
        {
            "id": "google",
            "name": "Google",
            "normalized_name": "google",
            "country": "US",
            "homepage_url": "https://research.google/",
            "aliases": ["Google Research"],
        },
        {
            "id": "nvidia",
            "name": "NVIDIA",
            "normalized_name": "nvidia",
            "country": "US",
            "homepage_url": "https://www.nvidia.com/",
            "aliases": ["Nvidia"],
        },
        {
            "id": "gatech",
            "name": "Georgia Institute of Technology",
            "normalized_name": "georgia institute of technology",
            "country": "US",
            "homepage_url": "https://www.gatech.edu/",
            "aliases": ["Georgia Tech"],
        },
        {
            "id": "ucsd",
            "name": "University of California, San Diego",
            "normalized_name": "university of california san diego",
            "country": "US",
            "homepage_url": "https://ucsd.edu/",
            "aliases": ["UC San Diego", "UCSD"],
        },
        {
            "id": "meta",
            "name": "Meta",
            "normalized_name": "meta",
            "country": "US",
            "homepage_url": "https://ai.meta.com/",
            "aliases": ["Meta AI"],
        },
        {
            "id": "princeton",
            "name": "Princeton University",
            "normalized_name": "princeton university",
            "country": "US",
            "homepage_url": "https://www.princeton.edu/",
            "aliases": ["Princeton"],
        },
        {
            "id": "usc",
            "name": "University of Southern California",
            "normalized_name": "university of southern california",
            "country": "US",
            "homepage_url": "https://www.usc.edu/",
            "aliases": ["USC"],
        },
        {
            "id": "essec",
            "name": "ESSEC Business School",
            "normalized_name": "essec business school",
            "country": "FR",
            "homepage_url": "https://www.essec.edu/",
            "aliases": ["ESSEC"],
        },
        {
            "id": "tu-delft",
            "name": "Delft University of Technology",
            "normalized_name": "delft university of technology",
            "country": "NL",
            "homepage_url": "https://www.tudelft.nl/",
            "aliases": ["TU Delft"],
        },
        {
            "id": "dotphoton",
            "name": "Dotphoton",
            "normalized_name": "dotphoton",
            "country": "CH",
            "homepage_url": "https://dotphoton.com/",
            "aliases": ["DotPhoton"],
        },
        {
            "id": "tsinghua",
            "name": "Tsinghua University",
            "normalized_name": "tsinghua university",
            "country": "CN",
            "homepage_url": "https://www.tsinghua.edu.cn/",
            "aliases": ["清华大学"],
        },
        {
            "id": "mila",
            "name": "Mila - Quebec AI Institute",
            "normalized_name": "mila quebec ai institute",
            "country": "CA",
            "homepage_url": "https://mila.quebec/",
            "aliases": ["Mila"],
        },
        {
            "id": "nyu",
            "name": "New York University",
            "normalized_name": "new york university",
            "country": "US",
            "homepage_url": "https://www.nyu.edu/",
            "aliases": ["NYU"],
        },
        {
            "id": "ualberta",
            "name": "University of Alberta",
            "normalized_name": "university of alberta",
            "country": "CA",
            "homepage_url": "https://www.ualberta.ca/",
            "aliases": ["UAlberta"],
        },
        {
            "id": "wuerzburg",
            "name": "University of Wurzburg",
            "normalized_name": "university of wurzburg",
            "country": "DE",
            "homepage_url": "https://www.uni-wuerzburg.de/",
            "aliases": ["University of Wuerzburg"],
        },
        {
            "id": "tu-darmstadt",
            "name": "Technical University of Darmstadt",
            "normalized_name": "technical university of darmstadt",
            "country": "DE",
            "homepage_url": "https://www.tu-darmstadt.de/",
            "aliases": ["TU Darmstadt"],
        },
        {
            "id": "cusp-ai",
            "name": "CuspAI",
            "normalized_name": "cuspai",
            "country": "GB",
            "homepage_url": "https://cusp.ai/",
            "aliases": ["Cusp AI", "CuspAI"],
        },
        {
            "id": "tum",
            "name": "Technical University of Munich",
            "normalized_name": "technical university of munich",
            "country": "DE",
            "homepage_url": "https://www.tum.de/",
            "aliases": ["TUM"],
        },
        {
            "id": "waterloo",
            "name": "University of Waterloo",
            "normalized_name": "university of waterloo",
            "country": "CA",
            "homepage_url": "https://uwaterloo.ca/",
            "aliases": ["Waterloo"],
        },
        {
            "id": "ml-collective",
            "name": "ML Collective",
            "normalized_name": "ml collective",
            "country": "US",
            "homepage_url": "https://mlcollective.org/",
            "aliases": ["ML Collective"],
        },
    ],
    "people": [
        {
            "id": "phillip-isola",
            "name": "Phillip Isola",
            "normalized_name": "phillip isola",
            "institution_id": "mit",
            "title": "Associate Professor, EECS",
            "homepage_url": "https://web.mit.edu/phillipi/index.html",
            "homepage_title": "Phillip Isola",
            "research_interests": "Computer vision, machine learning, artificial intelligence",
            "bio_summary": "Associate professor in EECS at MIT studying computer vision, machine learning, and AI.",
            "dblp_url": "https://dblp.org/pid/60/10108.html",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://web.mit.edu/phillipi/index.html",
            "homepage_source_snippet": "I am an associate professor in EECS at MIT studying computer vision, machine learning, and AI.",
        },
        {
            "id": "hedvig-kjellstrom",
            "name": "Hedvig Kjellstrom",
            "normalized_name": "hedvig kjellstrom",
            "institution_id": "kth",
            "title": "Professor, Robotics, Perception and Learning",
            "homepage_url": "https://www.kth.se/profile/hedvig",
            "homepage_title": "KTH | Hedvig Kjellstrom",
            "research_interests": "Computer vision, robotics, perception and learning",
            "bio_summary": "Professor in the Department of Robotics, Perception and Learning at KTH.",
            "dblp_url": "https://dblp.org/pid/08/7652.html",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://www.kth.se/profile/hedvig",
            "homepage_source_snippet": "I am a Professor in the Department of Robotics, Perception and Learning, KTH.",
        },
        {
            "id": "bolei-zhou",
            "name": "Bolei Zhou",
            "normalized_name": "bolei zhou",
            "institution_id": "ucla",
            "title": "Associate Professor, Computer Science",
            "homepage_url": "https://samueli.ucla.edu/people/bolei-zhou/",
            "homepage_title": "Bolei Zhou | UCLA Samueli School Of Engineering",
            "research_interests": "Computer vision, machine learning, artificial intelligence",
            "bio_summary": "Associate Professor of Computer Science at UCLA with research in computer vision, machine learning, and AI.",
            "dblp_url": "https://dblp.org/pid/180/6897.html",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://samueli.ucla.edu/people/bolei-zhou/",
            "homepage_source_snippet": "Research and interests: Computer Vision, Machine Learning, Artificial Intelligence.",
        },
        {
            "id": "carl-vondrick",
            "name": "Carl Vondrick",
            "normalized_name": "carl vondrick",
            "institution_id": "columbia",
            "title": "Associate Professor of Computer Science",
            "homepage_url": "https://www.cs.columbia.edu/~vondrick/",
            "homepage_title": "Carl Vondrick - Columbia University",
            "research_interests": "Computer vision, machine learning, multimodal perception",
            "bio_summary": "Professor in the computer science department at Columbia, also a researcher at Apple.",
            "dblp_url": "https://dblp.org/pid/139/3442.html",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://www.cs.columbia.edu/~vondrick/",
            "homepage_source_snippet": "I am a professor in the computer science department at Columbia, and I am also a researcher at Apple.",
        },
        {
            "id": "james-zou",
            "name": "James Zou",
            "normalized_name": "james zou",
            "institution_id": "stanford",
            "title": "Associate Professor of Biomedical Data Science",
            "homepage_url": "https://www.james-zou.com/",
            "homepage_title": "Machine learning | James Zou | Stanford",
            "research_interests": "Machine learning, AI for science, health and biotech",
            "bio_summary": "Associate Professor of Biomedical Data Science and, by courtesy, of CS and EE at Stanford.",
            "dblp_url": "https://dblp.org/pid/138/4512.html",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://www.james-zou.com/",
            "homepage_source_snippet": "I am an Associate Professor of Biomedical Data Science and, by courtesy, of CS and EE at Stanford.",
        },
        {
            "id": "jian-pei",
            "name": "Jian Pei",
            "normalized_name": "jian pei",
            "institution_id": "duke",
            "title": "Professor and Chair, Computer Science",
            "homepage_url": "https://sites.duke.edu/jianpei/",
            "homepage_title": "Jian Pei, Ph.D.",
            "research_interests": "Data science, big data, data mining, database systems",
            "bio_summary": "Professor and Chair of Duke University Department of Computer Science.",
            "dblp_url": "https://dblp.org/pid/p/JianPei.html",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://sites.duke.edu/jianpei/",
            "homepage_source_snippet": "Professor and Chair, Duke University Department of Computer Science.",
        },
        {
            "id": "yizhou-sun",
            "name": "Yizhou Sun",
            "normalized_name": "yizhou sun",
            "institution_id": "ucla",
            "title": "Professor, Computer Science",
            "homepage_url": "https://samueli.ucla.edu/people/yizhou-sun/",
            "homepage_title": "Yizhou Sun | UCLA Samueli School Of Engineering",
            "research_interests": "Data mining, machine learning, information retrieval, network science",
            "bio_summary": "Professor of Computer Science at UCLA with research in large-scale information and social networks.",
            "dblp_url": "https://dblp.org/pid/77/7580.html",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://web.cs.ucla.edu/~yzsun/Research.htm",
            "homepage_source_snippet": "My principal research interest is in large-scale information and social networks, and more generally in data mining, database systems, statistics, machine learning, information retrieval, and network science.",
        },
        {
            "id": "marzyeh-ghassemi",
            "name": "Marzyeh Ghassemi",
            "normalized_name": "marzyeh ghassemi",
            "institution_id": "mit",
            "title": "Associate Professor, EECS and IMES",
            "homepage_url": "https://mghassem.mit.edu/contact-2/",
            "homepage_title": "Marzyeh Ghassemi",
            "research_interests": "Healthcare ML, representation learning, healthy ML",
            "bio_summary": "Associate Professor in EECS and IMES at MIT and CIFAR AI Chair.",
            "dblp_url": "https://dblp.org/pid/122/2940.html",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://hst.mit.edu/faculty-research/faculty/ghassemi-marzyeh",
            "homepage_source_snippet": "Associate Professor, Electrical Engineering and Computer Science and Institute for Medical Engineering & Science, Massachusetts Institute of Technology.",
        },
        {
            "id": "nancy-chen",
            "name": "Nancy F. Chen",
            "normalized_name": "nancy f chen",
            "institution_id": "astar-i2r",
            "title": "A*STAR Fellow and Principal Scientist",
            "homepage_url": "https://www.a-star.edu.sg/i2r/our-people/nancy-f-chen",
            "homepage_title": "Nancy F. Chen | A*STAR I2R",
            "research_interests": "Speech, multimodal generative AI, AI for education",
            "bio_summary": "A*STAR fellow leading multimodal generative AI work at Institute for Infocomm Research.",
            "dblp_url": "https://dblp.org/pid/53/10825.html",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://neurips.cc/virtual/2025/organizers",
            "homepage_source_snippet": "Nancy F. Chen is an ASTAR fellow, who leads the Multimodal Generative AI group and heads the Artificial Intelligence for Education programme at I2R.",
        },
        {
            "id": "yisong-yue",
            "name": "Yisong Yue",
            "normalized_name": "yisong yue",
            "institution_id": "caltech",
            "title": "Professor of Computing and Mathematical Sciences",
            "homepage_url": "https://www.yisongyue.com/",
            "homepage_title": "Yisong Yue",
            "research_interests": "Machine learning, decision making, reinforcement learning",
            "bio_summary": "Professor at Caltech working on machine learning and decision making.",
            "dblp_url": "https://dblp.org/pid/89/2105.html",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_source_snippet": "Yisong Yue (Caltech & Asari AI) is listed as General Chair for ICLR 2025.",
        },
        {
            "id": "animesh-garg",
            "name": "Animesh Garg",
            "normalized_name": "animesh garg",
            "institution_id": "gatech",
            "title": "Program Chair",
            "homepage_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_title": "ICLR 2025 Committees",
            "research_interests": "Machine learning, robotics",
            "bio_summary": "Listed as Program Chair for ICLR 2025 with affiliation Georgia Institute of Technology and NVIDIA.",
            "dblp_url": "https://dblp.org/pid/156/1775.html",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_source_snippet": "Animesh Garg (Georgia Institute of Technology, Nvidia).",
        },
        {
            "id": "violet-peng",
            "name": "Nanyun (Violet) Peng",
            "normalized_name": "nanyun violet peng",
            "institution_id": "ucla",
            "title": "Program Chair",
            "homepage_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_title": "ICLR 2025 Committees",
            "research_interests": "Natural language processing, machine learning",
            "bio_summary": "Listed as Program Chair for ICLR 2025 with Google and UCLA affiliation.",
            "dblp_url": "https://dblp.org/pid/170/6814.html",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_source_snippet": "Nanyun (Violet) Peng (Google & University of California, Los Angeles).",
        },
        {
            "id": "fei-sha",
            "name": "Fei Sha",
            "normalized_name": "fei sha",
            "institution_id": "google",
            "title": "Program Chair",
            "homepage_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_title": "ICLR 2025 Committees",
            "research_interests": "Machine learning",
            "bio_summary": "Listed as Program Chair for ICLR 2025 with Google Research affiliation.",
            "dblp_url": "https://dblp.org/pid/38/9708.html",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_source_snippet": "Fei Sha (Google Research).",
        },
        {
            "id": "rose-yu",
            "name": "Rose Yu",
            "normalized_name": "rose yu",
            "institution_id": "ucsd",
            "title": "Program Chair",
            "homepage_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_title": "ICLR 2025 Committees",
            "research_interests": "Spatiotemporal learning, machine learning",
            "bio_summary": "Listed as Program Chair for ICLR 2025 with UC San Diego affiliation.",
            "dblp_url": "https://dblp.org/pid/189/4488.html",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_source_snippet": "Rose Yu (UC San Diego).",
        },
        {
            "id": "jiahao-chen",
            "name": "Jiahao Chen",
            "normalized_name": "jiahao chen",
            "institution_id": "google",
            "title": "Ethics Review Chair",
            "homepage_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_title": "ICLR 2025 Committees",
            "research_interests": "Responsible AI",
            "bio_summary": "Listed as Ethics Review Chair for ICLR 2025.",
            "dblp_url": "",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_source_snippet": "Ethics Review Chairs: Jiahao Chen.",
        },
        {
            "id": "emily-denton",
            "name": "Emily Denton",
            "normalized_name": "emily denton",
            "institution_id": "google",
            "title": "Ethics Review Chair",
            "homepage_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_title": "ICLR 2025 Committees",
            "research_interests": "Responsible ML",
            "bio_summary": "Listed as Ethics Review Chair for ICLR 2025 with Google affiliation.",
            "dblp_url": "https://dblp.org/pid/199/6326.html",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_source_snippet": "Emily Denton (Google).",
        },
        {
            "id": "ninareh-mehrabi",
            "name": "Ninareh Mehrabi",
            "normalized_name": "ninareh mehrabi",
            "institution_id": "meta",
            "title": "Ethics Review Chair",
            "homepage_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_title": "ICLR 2025 Committees",
            "research_interests": "Fairness in machine learning",
            "bio_summary": "Listed as Ethics Review Chair for ICLR 2025 with Meta affiliation.",
            "dblp_url": "",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_source_snippet": "Ninareh Mehrabi (Meta).",
        },
        {
            "id": "olga-russakovsky",
            "name": "Olga Russakovsky",
            "normalized_name": "olga russakovsky",
            "institution_id": "princeton",
            "title": "Ethics Review Chair",
            "homepage_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_title": "ICLR 2025 Committees",
            "research_interests": "Computer vision, AI fairness",
            "bio_summary": "Listed as Ethics Review Chair for ICLR 2025 with Princeton affiliation.",
            "dblp_url": "https://dblp.org/pid/73/10942.html",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_source_snippet": "Olga Russakovsky (Princeton University).",
        },
        {
            "id": "jieyu-zhao",
            "name": "Jieyu Zhao",
            "normalized_name": "jieyu zhao",
            "institution_id": "usc",
            "title": "Ethics Review Chair",
            "homepage_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_title": "ICLR 2025 Committees",
            "research_interests": "NLP fairness and ethics",
            "bio_summary": "Listed as Ethics Review Chair for ICLR 2025 with USC affiliation.",
            "dblp_url": "https://dblp.org/pid/175/6157.html",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_source_snippet": "Jieyu Zhao (University of Southern California).",
        },
        {
            "id": "zhenyu-xue",
            "name": "Zhenyu (Sherry) Xue",
            "normalized_name": "zhenyu sherry xue",
            "institution_id": "ml-collective",
            "title": "Workflow Chair",
            "homepage_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_title": "ICLR 2025 Committees",
            "research_interests": "Conference operations",
            "bio_summary": "Listed as Workflow Chair for ICLR 2025.",
            "dblp_url": "",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_source_snippet": "Workflow Chair: Zhenyu (Sherry) Xue (ICLR).",
        },
        {
            "id": "andrea-brown",
            "name": "Andrea Brown",
            "normalized_name": "andrea brown",
            "institution_id": "ml-collective",
            "title": "Executive Director",
            "homepage_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_title": "ICLR 2025 Committees",
            "research_interests": "Conference management",
            "bio_summary": "Listed as Executive Director for ICLR 2025.",
            "dblp_url": "",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_source_snippet": "Executive Director: Andrea Brown (ICLR).",
        },
        {
            "id": "pierre-alquier",
            "name": "Pierre Alquier",
            "normalized_name": "pierre alquier",
            "institution_id": "essec",
            "title": "Workshop Chair",
            "homepage_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_title": "ICLR 2025 Committees",
            "research_interests": "Machine learning",
            "bio_summary": "Listed as Workshop Chair for ICLR 2025.",
            "dblp_url": "https://dblp.org/pid/88/5627.html",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_source_snippet": "Pierre Alquier (ESSEC Business School).",
        },
        {
            "id": "adji-bousso-dieng",
            "name": "Adji Bousso Dieng",
            "normalized_name": "adji bousso dieng",
            "institution_id": "princeton",
            "title": "Workshop Chair",
            "homepage_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_title": "ICLR 2025 Committees",
            "research_interests": "Probabilistic machine learning",
            "bio_summary": "Listed as Workshop Chair for ICLR 2025.",
            "dblp_url": "https://dblp.org/pid/174/7187.html",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_source_snippet": "Adji Bousso Dieng (Princeton University).",
        },
        {
            "id": "nezihe-gurel",
            "name": "Nezihe Merve Gurel",
            "normalized_name": "nezihe merve gurel",
            "institution_id": "tu-delft",
            "title": "Workshop Chair",
            "homepage_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_title": "ICLR 2025 Committees",
            "research_interests": "Machine learning",
            "bio_summary": "Listed as Workshop Chair for ICLR 2025.",
            "dblp_url": "",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_source_snippet": "Nezihe Merve Gurel (TU Delft).",
        },
        {
            "id": "luis-oala",
            "name": "Luis Oala",
            "normalized_name": "luis oala",
            "institution_id": "dotphoton",
            "title": "Workshop Chair",
            "homepage_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_title": "ICLR 2025 Committees",
            "research_interests": "Machine learning systems",
            "bio_summary": "Listed as Workshop Chair for ICLR 2025.",
            "dblp_url": "",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_source_snippet": "Luis Oala (Dotphoton).",
        },
        {
            "id": "yanan-sui",
            "name": "Yanan Sui",
            "normalized_name": "yanan sui",
            "institution_id": "tsinghua",
            "title": "Workshop Chair",
            "homepage_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_title": "ICLR 2025 Committees",
            "research_interests": "Machine learning",
            "bio_summary": "Listed as Workshop Chair for ICLR 2025.",
            "dblp_url": "",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_source_snippet": "Yanan Sui (Tsinghua University).",
        },
        {
            "id": "pablo-castro",
            "name": "Pablo Samuel Castro",
            "normalized_name": "pablo samuel castro",
            "institution_id": "mila",
            "title": "Diversity Equity and Inclusion Chair",
            "homepage_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_title": "ICLR 2025 Committees",
            "research_interests": "Reinforcement learning",
            "bio_summary": "Listed as Diversity Equity and Inclusion Chair for ICLR 2025.",
            "dblp_url": "https://dblp.org/pid/143/8734.html",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_source_snippet": "Pablo Samuel Castro (Google DeepMind / U. de Montreal / Mila).",
        },
        {
            "id": "erin-grant",
            "name": "Erin Grant",
            "normalized_name": "erin grant",
            "institution_id": "nyu",
            "title": "Diversity Equity and Inclusion Chair",
            "homepage_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_title": "ICLR 2025 Committees",
            "research_interests": "Machine learning",
            "bio_summary": "Listed as Diversity Equity and Inclusion Chair for ICLR 2025.",
            "dblp_url": "",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_source_snippet": "Erin Grant (New York University / University of Alberta).",
        },
        {
            "id": "carlo-deramo",
            "name": "Carlo D'Eramo",
            "normalized_name": "carlo deramo",
            "institution_id": "tu-darmstadt",
            "title": "Social Chair",
            "homepage_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_title": "ICLR 2025 Committees",
            "research_interests": "Reinforcement learning",
            "bio_summary": "Listed as Social Chair for ICLR 2025.",
            "dblp_url": "https://dblp.org/pid/200/8772.html",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_source_snippet": "Carlo D'Eramo (University of Wurzburg / TU Darmstadt).",
        },
        {
            "id": "david-dobre",
            "name": "David Dobre",
            "normalized_name": "david dobre",
            "institution_id": "mila",
            "title": "Blog Post Chair",
            "homepage_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_title": "ICLR 2025 Committees",
            "research_interests": "Machine learning communication",
            "bio_summary": "Listed as Blog Post Chair for ICLR 2025.",
            "dblp_url": "",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_source_snippet": "David Dobre (Mila).",
        },
        {
            "id": "nicholas-gao",
            "name": "Nicholas Gao",
            "normalized_name": "nicholas gao",
            "institution_id": "cusp-ai",
            "title": "Blog Post Chair",
            "homepage_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_title": "ICLR 2025 Committees",
            "research_interests": "AI systems",
            "bio_summary": "Listed as Blog Post Chair for ICLR 2025.",
            "dblp_url": "",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_source_snippet": "Nicholas Gao (Cusp AI).",
        },
        {
            "id": "jonas-kohler",
            "name": "Jonas Kohler",
            "normalized_name": "jonas kohler",
            "institution_id": "cusp-ai",
            "title": "Blog Post Chair",
            "homepage_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_title": "ICLR 2025 Committees",
            "research_interests": "Optimization and learning",
            "bio_summary": "Listed as Blog Post Chair for ICLR 2025.",
            "dblp_url": "https://dblp.org/pid/204/4130.html",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_source_snippet": "Jonas Kohler (CuspAI).",
        },
        {
            "id": "leo-schwinn",
            "name": "Leo Schwinn",
            "normalized_name": "leo schwinn",
            "institution_id": "tum",
            "title": "Blog Post Chair",
            "homepage_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_title": "ICLR 2025 Committees",
            "research_interests": "Machine learning",
            "bio_summary": "Listed as Blog Post Chair for ICLR 2025.",
            "dblp_url": "",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_source_snippet": "Leo Schwinn (Technical University Munich).",
        },
        {
            "id": "sophie-xhonneux",
            "name": "Sophie Xhonneux",
            "normalized_name": "sophie xhonneux",
            "institution_id": "mila",
            "title": "Blog Post Chair",
            "homepage_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_title": "ICLR 2025 Committees",
            "research_interests": "Machine learning",
            "bio_summary": "Listed as Blog Post Chair for ICLR 2025.",
            "dblp_url": "",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_source_snippet": "Sophie Xhonneux (Mila/University of Montreal).",
        },
        {
            "id": "francesca-zhoufan-li",
            "name": "Francesca-Zhoufan Li",
            "normalized_name": "francesca zhoufan li",
            "institution_id": "caltech",
            "title": "Volunteer Chair",
            "homepage_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_title": "ICLR 2025 Committees",
            "research_interests": "Machine learning",
            "bio_summary": "Listed as Volunteer Chair for ICLR 2025.",
            "dblp_url": "",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_source_snippet": "Francesca-Zhoufan Li (Caltech).",
        },
        {
            "id": "jason-yang",
            "name": "Jason Yang",
            "normalized_name": "jason yang",
            "institution_id": "caltech",
            "title": "Volunteer Chair",
            "homepage_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_title": "ICLR 2025 Committees",
            "research_interests": "Machine learning",
            "bio_summary": "Listed as Volunteer Chair for ICLR 2025.",
            "dblp_url": "",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_source_snippet": "Jason Yang (Caltech).",
        },
        {
            "id": "rosanne-liu",
            "name": "Rosanne Liu",
            "normalized_name": "rosanne liu",
            "institution_id": "ml-collective",
            "title": "Mentor Chair",
            "homepage_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_title": "ICLR 2025 Committees",
            "research_interests": "Machine learning",
            "bio_summary": "Listed as Mentor Chair for ICLR 2025.",
            "dblp_url": "https://dblp.org/pid/181/3584.html",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_source_snippet": "Rosanne Liu (ML Collective; Google DeepMind).",
        },
        {
            "id": "freda-shi",
            "name": "Freda Shi",
            "normalized_name": "freda shi",
            "institution_id": "waterloo",
            "title": "Mentor Chair",
            "homepage_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_title": "ICLR 2025 Committees",
            "research_interests": "Natural language processing",
            "bio_summary": "Listed as Mentor Chair for ICLR 2025.",
            "dblp_url": "https://dblp.org/pid/235/9049.html",
            "semantic_scholar_url": "",
            "homepage_source_url": "https://iclr.cc/Conferences/2025/Committees",
            "homepage_source_snippet": "Freda Shi (University of Waterloo).",
        },
    ],
    "roles": [
        {
            "conference_id": "cvpr-2025",
            "person_id": "phillip-isola",
            "institution_id": "mit",
            "role_type": "Program Chair",
            "source_url": "https://cvpr.thecvf.com/Conferences/2025/Organizers",
            "source_snippet": "Program Chairs: Phillip Isola (MIT).",
            "confidence_score": 0.99,
        },
        {
            "conference_id": "cvpr-2025",
            "person_id": "hedvig-kjellstrom",
            "institution_id": "kth",
            "role_type": "Program Chair",
            "source_url": "https://cvpr.thecvf.com/Conferences/2025/Organizers",
            "source_snippet": "Program Chairs: Hedvig Kjellstrom (KTH Royal Institute of Technology).",
            "confidence_score": 0.99,
        },
        {
            "conference_id": "cvpr-2025",
            "person_id": "bolei-zhou",
            "institution_id": "ucla",
            "role_type": "Tutorial Chair",
            "source_url": "https://cvpr.thecvf.com/Conferences/2025/Organizers",
            "source_snippet": "Tutorial Chairs: Bolei Zhou (University of California, Los Angeles).",
            "confidence_score": 0.98,
        },
        {
            "conference_id": "iclr-2025",
            "person_id": "carl-vondrick",
            "institution_id": "columbia",
            "role_type": "Senior Program Chair",
            "source_url": "https://iclr.cc/Conferences/2025/Committees",
            "source_snippet": "Senior Program Chair: Carl Vondrick (Columbia University & Apple).",
            "confidence_score": 0.99,
        },
        {
            "conference_id": "iclr-2025",
            "person_id": "james-zou",
            "institution_id": "stanford",
            "role_type": "Associate Program Chair",
            "source_url": "https://iclr.cc/Conferences/2025/Committees",
            "source_snippet": "Associate Program Chair: James Zou (Stanford University).",
            "confidence_score": 0.99,
        },
        {
            "conference_id": "iclr-2025",
            "person_id": "yisong-yue",
            "institution_id": "caltech",
            "role_type": "General Chair",
            "source_url": "https://iclr.cc/Conferences/2025/Committees",
            "source_snippet": "General Chair: Yisong Yue (Caltech & Asari AI).",
            "confidence_score": 0.99,
        },
        {
            "conference_id": "iclr-2025",
            "person_id": "animesh-garg",
            "institution_id": "gatech",
            "role_type": "Program Chair",
            "source_url": "https://iclr.cc/Conferences/2025/Committees",
            "source_snippet": "Program Chairs: Animesh Garg (Georgia Institute of Technology, Nvidia).",
            "confidence_score": 0.98,
        },
        {
            "conference_id": "iclr-2025",
            "person_id": "violet-peng",
            "institution_id": "ucla",
            "role_type": "Program Chair",
            "source_url": "https://iclr.cc/Conferences/2025/Committees",
            "source_snippet": "Program Chairs: Nanyun (Violet) Peng (Google & University of California, Los Angeles).",
            "confidence_score": 0.98,
        },
        {
            "conference_id": "iclr-2025",
            "person_id": "fei-sha",
            "institution_id": "google",
            "role_type": "Program Chair",
            "source_url": "https://iclr.cc/Conferences/2025/Committees",
            "source_snippet": "Program Chairs: Fei Sha (Google Research).",
            "confidence_score": 0.98,
        },
        {
            "conference_id": "iclr-2025",
            "person_id": "rose-yu",
            "institution_id": "ucsd",
            "role_type": "Program Chair",
            "source_url": "https://iclr.cc/Conferences/2025/Committees",
            "source_snippet": "Program Chairs: Rose Yu (UC San Diego).",
            "confidence_score": 0.98,
        },
        {
            "conference_id": "iclr-2025",
            "person_id": "jiahao-chen",
            "institution_id": "google",
            "role_type": "Ethics Review Chair",
            "source_url": "https://iclr.cc/Conferences/2025/Committees",
            "source_snippet": "Ethics Review Chairs: Jiahao Chen.",
            "confidence_score": 0.95,
        },
        {
            "conference_id": "iclr-2025",
            "person_id": "emily-denton",
            "institution_id": "google",
            "role_type": "Ethics Review Chair",
            "source_url": "https://iclr.cc/Conferences/2025/Committees",
            "source_snippet": "Ethics Review Chairs: Emily Denton (Google).",
            "confidence_score": 0.98,
        },
        {
            "conference_id": "iclr-2025",
            "person_id": "ninareh-mehrabi",
            "institution_id": "meta",
            "role_type": "Ethics Review Chair",
            "source_url": "https://iclr.cc/Conferences/2025/Committees",
            "source_snippet": "Ethics Review Chairs: Ninareh Mehrabi (Meta).",
            "confidence_score": 0.98,
        },
        {
            "conference_id": "iclr-2025",
            "person_id": "olga-russakovsky",
            "institution_id": "princeton",
            "role_type": "Ethics Review Chair",
            "source_url": "https://iclr.cc/Conferences/2025/Committees",
            "source_snippet": "Ethics Review Chairs: Olga Russakovsky (Princeton University).",
            "confidence_score": 0.99,
        },
        {
            "conference_id": "iclr-2025",
            "person_id": "jieyu-zhao",
            "institution_id": "usc",
            "role_type": "Ethics Review Chair",
            "source_url": "https://iclr.cc/Conferences/2025/Committees",
            "source_snippet": "Ethics Review Chairs: Jieyu Zhao (University of Southern California).",
            "confidence_score": 0.99,
        },
        {
            "conference_id": "iclr-2025",
            "person_id": "zhenyu-xue",
            "institution_id": "ml-collective",
            "role_type": "Workflow Chair",
            "source_url": "https://iclr.cc/Conferences/2025/Committees",
            "source_snippet": "Workflow Chair: Zhenyu (Sherry) Xue (ICLR).",
            "confidence_score": 0.95,
        },
        {
            "conference_id": "iclr-2025",
            "person_id": "andrea-brown",
            "institution_id": "ml-collective",
            "role_type": "Executive Director",
            "source_url": "https://iclr.cc/Conferences/2025/Committees",
            "source_snippet": "Executive Director: Andrea Brown (ICLR).",
            "confidence_score": 0.95,
        },
        {
            "conference_id": "iclr-2025",
            "person_id": "pierre-alquier",
            "institution_id": "essec",
            "role_type": "Workshop Chair",
            "source_url": "https://iclr.cc/Conferences/2025/Committees",
            "source_snippet": "Workshop Chairs: Pierre Alquier (ESSEC Business School).",
            "confidence_score": 0.98,
        },
        {
            "conference_id": "iclr-2025",
            "person_id": "adji-bousso-dieng",
            "institution_id": "princeton",
            "role_type": "Workshop Chair",
            "source_url": "https://iclr.cc/Conferences/2025/Committees",
            "source_snippet": "Workshop Chairs: Adji Bousso Dieng (Princeton University).",
            "confidence_score": 0.99,
        },
        {
            "conference_id": "iclr-2025",
            "person_id": "nezihe-gurel",
            "institution_id": "tu-delft",
            "role_type": "Workshop Chair",
            "source_url": "https://iclr.cc/Conferences/2025/Committees",
            "source_snippet": "Workshop Chairs: Nezihe Merve Gurel (TU Delft).",
            "confidence_score": 0.97,
        },
        {
            "conference_id": "iclr-2025",
            "person_id": "luis-oala",
            "institution_id": "dotphoton",
            "role_type": "Workshop Chair",
            "source_url": "https://iclr.cc/Conferences/2025/Committees",
            "source_snippet": "Workshop Chairs: Luis Oala (Dotphoton).",
            "confidence_score": 0.96,
        },
        {
            "conference_id": "iclr-2025",
            "person_id": "yanan-sui",
            "institution_id": "tsinghua",
            "role_type": "Workshop Chair",
            "source_url": "https://iclr.cc/Conferences/2025/Committees",
            "source_snippet": "Workshop Chairs: Yanan Sui (Tsinghua University).",
            "confidence_score": 0.99,
        },
        {
            "conference_id": "iclr-2025",
            "person_id": "pablo-castro",
            "institution_id": "mila",
            "role_type": "Diversity Equity and Inclusion Chair",
            "source_url": "https://iclr.cc/Conferences/2025/Committees",
            "source_snippet": "Diversity Equity and Inclusion Chairs: Pablo Samuel Castro (Google DeepMind / U. de Montreal / Mila).",
            "confidence_score": 0.97,
        },
        {
            "conference_id": "iclr-2025",
            "person_id": "erin-grant",
            "institution_id": "nyu",
            "role_type": "Diversity Equity and Inclusion Chair",
            "source_url": "https://iclr.cc/Conferences/2025/Committees",
            "source_snippet": "Diversity Equity and Inclusion Chairs: Erin Grant (New York University / University of Alberta).",
            "confidence_score": 0.97,
        },
        {
            "conference_id": "iclr-2025",
            "person_id": "carlo-deramo",
            "institution_id": "tu-darmstadt",
            "role_type": "Social Chair",
            "source_url": "https://iclr.cc/Conferences/2025/Committees",
            "source_snippet": "Social Chair: Carlo D'Eramo (University of Wurzburg / TU Darmstadt).",
            "confidence_score": 0.96,
        },
        {
            "conference_id": "iclr-2025",
            "person_id": "david-dobre",
            "institution_id": "mila",
            "role_type": "Blog Post Chair",
            "source_url": "https://iclr.cc/Conferences/2025/Committees",
            "source_snippet": "Blog Post Chairs: David Dobre (Mila).",
            "confidence_score": 0.96,
        },
        {
            "conference_id": "iclr-2025",
            "person_id": "nicholas-gao",
            "institution_id": "cusp-ai",
            "role_type": "Blog Post Chair",
            "source_url": "https://iclr.cc/Conferences/2025/Committees",
            "source_snippet": "Blog Post Chairs: Nicholas Gao (Cusp AI).",
            "confidence_score": 0.96,
        },
        {
            "conference_id": "iclr-2025",
            "person_id": "jonas-kohler",
            "institution_id": "cusp-ai",
            "role_type": "Blog Post Chair",
            "source_url": "https://iclr.cc/Conferences/2025/Committees",
            "source_snippet": "Blog Post Chairs: Jonas Kohler (CuspAI).",
            "confidence_score": 0.96,
        },
        {
            "conference_id": "iclr-2025",
            "person_id": "leo-schwinn",
            "institution_id": "tum",
            "role_type": "Blog Post Chair",
            "source_url": "https://iclr.cc/Conferences/2025/Committees",
            "source_snippet": "Blog Post Chairs: Leo Schwinn (Technical University Munich).",
            "confidence_score": 0.96,
        },
        {
            "conference_id": "iclr-2025",
            "person_id": "sophie-xhonneux",
            "institution_id": "mila",
            "role_type": "Blog Post Chair",
            "source_url": "https://iclr.cc/Conferences/2025/Committees",
            "source_snippet": "Blog Post Chairs: Sophie Xhonneux (Mila/University of Montreal).",
            "confidence_score": 0.96,
        },
        {
            "conference_id": "iclr-2025",
            "person_id": "francesca-zhoufan-li",
            "institution_id": "caltech",
            "role_type": "Volunteer Chair",
            "source_url": "https://iclr.cc/Conferences/2025/Committees",
            "source_snippet": "Volunteer Chairs: Francesca-Zhoufan Li (Caltech).",
            "confidence_score": 0.97,
        },
        {
            "conference_id": "iclr-2025",
            "person_id": "jason-yang",
            "institution_id": "caltech",
            "role_type": "Volunteer Chair",
            "source_url": "https://iclr.cc/Conferences/2025/Committees",
            "source_snippet": "Volunteer Chairs: Jason Yang (Caltech).",
            "confidence_score": 0.97,
        },
        {
            "conference_id": "iclr-2025",
            "person_id": "rosanne-liu",
            "institution_id": "ml-collective",
            "role_type": "Mentor Chair",
            "source_url": "https://iclr.cc/Conferences/2025/Committees",
            "source_snippet": "Mentor Chairs: Rosanne Liu (ML Collective; Google DeepMind).",
            "confidence_score": 0.96,
        },
        {
            "conference_id": "iclr-2025",
            "person_id": "freda-shi",
            "institution_id": "waterloo",
            "role_type": "Mentor Chair",
            "source_url": "https://iclr.cc/Conferences/2025/Committees",
            "source_snippet": "Mentor Chairs: Freda Shi (University of Waterloo).",
            "confidence_score": 0.98,
        },
        {
            "conference_id": "kdd-2025",
            "person_id": "jian-pei",
            "institution_id": "duke",
            "role_type": "General Chair",
            "source_url": "https://kdd2025.kdd.org/acm-kdd-2025-organizing-committee/",
            "source_snippet": "General Chairs: Jian Pei, Duke University.",
            "confidence_score": 0.99,
        },
        {
            "conference_id": "kdd-2025",
            "person_id": "yizhou-sun",
            "institution_id": "ucla",
            "role_type": "Research Track Program Chair",
            "source_url": "https://kdd2025.kdd.org/acm-kdd-2025-organizing-committee/",
            "source_snippet": "Research Track Program Chairs: Yizhou Sun, University of California, Los Angeles.",
            "confidence_score": 0.99,
        },
        {
            "conference_id": "neurips-2025",
            "person_id": "marzyeh-ghassemi",
            "institution_id": "mit",
            "role_type": "Program Chair",
            "source_url": "https://neurips.cc/virtual/2025/organizers",
            "source_snippet": "Marzyeh Ghassemi is listed as Program Chair for NeurIPS 2025.",
            "confidence_score": 0.98,
        },
        {
            "conference_id": "neurips-2025",
            "person_id": "nancy-chen",
            "institution_id": "astar-i2r",
            "role_type": "Program Chair",
            "source_url": "https://neurips.cc/virtual/2025/organizers",
            "source_snippet": "Nancy Chen is listed as Program Chair for NeurIPS 2025.",
            "confidence_score": 0.97,
        },
    ],
}


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS conferences (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  acronym TEXT NOT NULL,
  year INTEGER NOT NULL,
  field TEXT NOT NULL,
  rank_label TEXT NOT NULL,
  official_url TEXT NOT NULL,
  summary TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS institutions (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  normalized_name TEXT NOT NULL,
  country TEXT NOT NULL,
  homepage_url TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS institution_aliases (
  institution_id TEXT NOT NULL,
  alias TEXT NOT NULL,
  FOREIGN KEY (institution_id) REFERENCES institutions(id)
);

CREATE TABLE IF NOT EXISTS people (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  normalized_name TEXT NOT NULL,
  institution_id TEXT NOT NULL,
  title TEXT NOT NULL,
  homepage_url TEXT NOT NULL,
  homepage_title TEXT NOT NULL,
  research_interests TEXT NOT NULL,
  bio_summary TEXT NOT NULL,
  dblp_url TEXT NOT NULL,
  semantic_scholar_url TEXT NOT NULL,
  photo_url TEXT NOT NULL,
  homepage_source_url TEXT NOT NULL,
  homepage_source_snippet TEXT NOT NULL,
  FOREIGN KEY (institution_id) REFERENCES institutions(id)
);

CREATE TABLE IF NOT EXISTS roles (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  conference_id TEXT NOT NULL,
  person_id TEXT NOT NULL,
  institution_id TEXT NOT NULL,
  role_type TEXT NOT NULL,
  source_url TEXT NOT NULL,
  source_snippet TEXT NOT NULL,
  confidence_score REAL NOT NULL,
  FOREIGN KEY (conference_id) REFERENCES conferences(id),
  FOREIGN KEY (person_id) REFERENCES people(id),
  FOREIGN KEY (institution_id) REFERENCES institutions(id)
);
"""


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database() -> None:
    conn = get_connection()
    conn.executescript(SCHEMA_SQL)
    people_columns = {
        row["name"] for row in conn.execute("PRAGMA table_info(people)").fetchall()
    }
    if "photo_url" not in people_columns:
        conn.execute("ALTER TABLE people ADD COLUMN photo_url TEXT NOT NULL DEFAULT ''")
    conn.execute("DELETE FROM roles")
    conn.execute("DELETE FROM institution_aliases")
    conn.execute("DELETE FROM people")
    conn.execute("DELETE FROM institutions")
    conn.execute("DELETE FROM conferences")

    for conference in SEED_DATA["conferences"]:
        conn.execute(
            """
            INSERT INTO conferences (id, name, acronym, year, field, rank_label, official_url, summary)
            VALUES (:id, :name, :acronym, :year, :field, :rank_label, :official_url, :summary)
            """,
            conference,
        )

    for institution in SEED_DATA["institutions"]:
        conn.execute(
            """
            INSERT INTO institutions (id, name, normalized_name, country, homepage_url)
            VALUES (:id, :name, :normalized_name, :country, :homepage_url)
            """,
            institution,
        )
        for alias in institution["aliases"]:
            conn.execute(
                "INSERT INTO institution_aliases (institution_id, alias) VALUES (?, ?)",
                (institution["id"], alias),
            )

    for person in SEED_DATA["people"]:
        person.setdefault("photo_url", "")
        conn.execute(
            """
            INSERT INTO people (
              id, name, normalized_name, institution_id, title, homepage_url, homepage_title,
              research_interests, bio_summary, dblp_url, semantic_scholar_url, photo_url,
              homepage_source_url, homepage_source_snippet
            ) VALUES (
              :id, :name, :normalized_name, :institution_id, :title, :homepage_url, :homepage_title,
              :research_interests, :bio_summary, :dblp_url, :semantic_scholar_url, :photo_url,
              :homepage_source_url, :homepage_source_snippet
            )
            """,
            person,
        )

    for role in SEED_DATA["roles"]:
        conn.execute(
            """
            INSERT INTO roles (
              conference_id, person_id, institution_id, role_type, source_url, source_snippet, confidence_score
            ) VALUES (
              :conference_id, :person_id, :institution_id, :role_type, :source_url, :source_snippet, :confidence_score
            )
            """,
            role,
        )

    conn.commit()
    conn.close()


def row_to_dict(row: sqlite3.Row) -> Dict[str, Any]:
    return {key: row[key] for key in row.keys()}


PHOTO_CACHE: Dict[str, str] = {}
SEARCH_CACHE: Dict[str, List[str]] = {}
HOMEPAGE_CACHE: Dict[str, str] = {}
PHOTO_OVERRIDES: Dict[str, str] = {
    "david-dobre": "https://mila.quebec/sites/default/files/styles/focal_crop_square_500_500/public/promotedcontent/13391/template-rond-13.jpg.webp?h=57024e64&itok=Qxt-8Ope",
    "olga-russakovsky": "https://www.cs.princeton.edu/sites/default/files/styles/profile_image/public/2025-12/olgarussakovsky_website%20directory.jpg?h=eaa508eb&itok=V4Qtzs2U",
}


def is_committee_like_url(url: str) -> bool:
    lower_url = (url or "").lower()
    blocked_keywords = (
        "/committees",
        "/committee",
        "/organizers",
        "/organising",
        "iclr.cc/conferences/",
        "neurips.cc/virtual/",
        "kdd.org",
        "thecvf.com/conferences/",
    )
    return any(keyword in lower_url for keyword in blocked_keywords)


def search_candidate_pages(person_name: str, institution_name: str) -> List[str]:
    cache_key = f"{person_name}|{institution_name}".strip().lower()
    if cache_key in SEARCH_CACHE:
        return SEARCH_CACHE[cache_key]

    query = quote_plus(f"{person_name} {institution_name} homepage")
    url = f"https://duckduckgo.com/html/?q={query}"
    try:
        request = Request(
            url,
            headers={
                "User-Agent": "Mozilla/5.0 (compatible; ConfLinkBot/1.0)",
                "Accept": "text/html,application/xhtml+xml",
            },
        )
        with urlopen(request, timeout=5) as response:
            html = response.read(500_000).decode("utf-8", errors="ignore")
    except Exception:
        SEARCH_CACHE[cache_key] = []
        return []

    candidates: List[str] = []
    for encoded in re.findall(r"uddg=([^&\"'>]+)", html, flags=re.IGNORECASE):
        decoded = unquote(encoded)
        if not decoded.startswith(("http://", "https://")):
            continue
        lower = decoded.lower()
        if any(
            bad in lower
            for bad in ("google.com/search", "linkedin.", "twitter.com", "x.com", "facebook.com")
        ):
            continue
        if decoded not in candidates:
            candidates.append(decoded)
        if len(candidates) >= 5:
            break

    SEARCH_CACHE[cache_key] = candidates
    return candidates


def choose_best_homepage(candidates: List[str], person_name: str, institution_name: str) -> str:
    name_tokens = [token.lower() for token in re.split(r"[^a-zA-Z]+", person_name) if token]
    inst_tokens = [token.lower() for token in re.split(r"[^a-zA-Z]+", institution_name) if len(token) > 2]

    ranked: List[tuple[int, str]] = []
    for candidate in candidates:
        lower = candidate.lower()
        if is_committee_like_url(lower):
            continue
        if any(
            blocked in lower
            for blocked in (
                "linkedin.com",
                "twitter.com",
                "x.com/",
                "facebook.com",
                "google.com/search",
                "openreview.net",
            )
        ):
            continue
        score = 0
        if any(token in lower for token in name_tokens):
            score += 5
        if any(token in lower for token in inst_tokens[:3]):
            score += 2
        if any(domain in lower for domain in (".edu", ".ac.", "cs.", "faculty", "people", "profile", "lab")):
            score += 3
        if "scholar.googleusercontent.com" in lower:
            score -= 5
        ranked.append((score, candidate))

    ranked.sort(key=lambda item: item[0], reverse=True)
    return ranked[0][1] if ranked else ""


def resolve_person_homepage(
    conn: sqlite3.Connection,
    person_id: str,
    homepage_url: str,
    person_name: str,
    institution_name: str,
) -> str:
    if person_id in HOMEPAGE_CACHE:
        return HOMEPAGE_CACHE[person_id]

    normalized_homepage = (homepage_url or "").strip()
    if normalized_homepage and not is_committee_like_url(normalized_homepage):
        HOMEPAGE_CACHE[person_id] = normalized_homepage
        return normalized_homepage

    candidates = search_candidate_pages(person_name, institution_name)
    resolved = choose_best_homepage(candidates, person_name, institution_name)
    if resolved:
        conn.execute("UPDATE people SET homepage_url = ? WHERE id = ?", (resolved, person_id))
        conn.commit()
        HOMEPAGE_CACHE[person_id] = resolved
        return resolved

    HOMEPAGE_CACHE[person_id] = normalized_homepage
    return normalized_homepage


def build_homepage_fallback(person_name: str, institution_name: str) -> str:
    query = quote_plus(f"{person_name} {institution_name} homepage")
    return f"https://www.google.com/search?q={query}"


def sanitize_homepage_url(homepage_url: str, person_name: str, institution_name: str) -> str:
    normalized = (homepage_url or "").strip()
    if normalized and not is_committee_like_url(normalized):
        return normalized
    return build_homepage_fallback(person_name, institution_name)


def get_person_homepage(conn: sqlite3.Connection, person_id: str) -> Dict[str, str]:
    person = conn.execute(
        """
        SELECT p.id, p.name, p.homepage_url, i.name AS institution_name
        FROM people p
        JOIN institutions i ON i.id = p.institution_id
        WHERE p.id = ?
        """,
        (person_id,),
    ).fetchone()
    if not person:
        return {"homepage_url": ""}

    homepage_url = person["homepage_url"] or ""
    if homepage_url and not is_committee_like_url(homepage_url):
        return {"homepage_url": homepage_url}

    resolved = resolve_person_homepage(
        conn,
        person["id"],
        homepage_url,
        person["name"],
        person["institution_name"],
    )
    if resolved and not is_committee_like_url(resolved):
        return {"homepage_url": resolved}

    return {"homepage_url": build_homepage_fallback(person["name"], person["institution_name"])}


def discover_photo_url(page_url: str, person_name: str = "") -> str:
    if not page_url or not page_url.startswith(("http://", "https://")):
        return ""
    if page_url in PHOTO_CACHE:
        return PHOTO_CACHE[page_url]

    try:
        request = Request(
            page_url,
            headers={
                "User-Agent": "Mozilla/5.0 (compatible; ConfLinkBot/1.0)",
                "Accept": "text/html,application/xhtml+xml",
            },
        )
        with urlopen(request, timeout=4) as response:
            raw = response.read(400_000)
        html = raw.decode("utf-8", errors="ignore")
    except Exception:
        PHOTO_CACHE[page_url] = ""
        return ""

    candidates: List[str] = []
    for pattern in (
        r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)["\']',
        r'<meta[^>]+name=["\']twitter:image["\'][^>]+content=["\']([^"\']+)["\']',
        r'<link[^>]+rel=["\']image_src["\'][^>]+href=["\']([^"\']+)["\']',
    ):
        matches = re.findall(pattern, html, flags=re.IGNORECASE)
        for candidate in matches:
            absolute = urljoin(page_url, unescape(candidate.strip()))
            if absolute.startswith(("http://", "https://")):
                candidates.append(absolute)

    for _, css_url in re.findall(
        r"url\(([\"']?)([^)\"']+\.(?:jpg|jpeg|png|webp)(?:\?[^)\"']*)?)\1\)",
        html,
        flags=re.IGNORECASE,
    ):
        absolute = urljoin(page_url, unescape(css_url.strip()))
        if absolute.startswith(("http://", "https://")):
            candidates.append(absolute)

    for before_src, src_url, after_src in re.findall(
        r"<img([^>]*?)src=[\"']([^\"']+)[\"']([^>]*)>",
        html,
        flags=re.IGNORECASE,
    ):
        all_attrs = f"{before_src} {after_src}".lower()
        if any(bad in all_attrs for bad in ("logo", "icon", "sprite", "advert")):
            continue
        absolute = urljoin(page_url, unescape(src_url.strip()))
        if not absolute.startswith(("http://", "https://")):
            continue
        if any(good in all_attrs for good in ("avatar", "profile", "headshot", "portrait", "photo", "people", "faculty")):
            candidates.append(absolute)
            continue
        if re.search(r"\.(jpg|jpeg|png|webp)(\?|$)", absolute, flags=re.IGNORECASE):
            candidates.append(absolute)

    name_tokens = [token.lower() for token in re.split(r"[^a-zA-Z]+", person_name) if token]
    ranked: List[str] = []
    for url in candidates:
        lower = url.lower()
        if any(x in lower for x in ("logo", "icon", "sprite")):
            continue
        score = 0
        if any(t in lower for t in ("avatar", "profile", "headshot", "portrait", "photo")):
            score += 3
        if any(token in lower for token in name_tokens):
            score += 4
        if any(t in lower for t in ("template", "default", "placeholder", "logo")):
            score -= 5
        if any(lower.endswith(ext) for ext in (".jpg", ".jpeg", ".png", ".webp")):
            score += 1
        ranked.append((score, url))

    ranked.sort(key=lambda item: item[0], reverse=True)
    if ranked:
        PHOTO_CACHE[page_url] = ranked[0][1]
        return ranked[0][1]

    PHOTO_CACHE[page_url] = ""
    return ""


def get_person_photo(conn: sqlite3.Connection, person_id: str) -> Dict[str, str]:
    if person_id in PHOTO_OVERRIDES:
        override = PHOTO_OVERRIDES[person_id]
        conn.execute("UPDATE people SET photo_url = ? WHERE id = ?", (override, person_id))
        conn.commit()
        return {"photo_url": override}

    person = conn.execute(
        """
        SELECT p.photo_url, p.homepage_url, p.name, i.name AS institution_name
        FROM people p
        JOIN institutions i ON i.id = p.institution_id
        WHERE p.id = ?
        """,
        (person_id,),
    ).fetchone()
    if not person:
        return {"photo_url": ""}

    if person["photo_url"]:
        return {"photo_url": person["photo_url"]}

    candidate_pages: List[str] = []
    homepage_url = person["homepage_url"] or ""
    if homepage_url and not is_committee_like_url(homepage_url):
        candidate_pages.append(homepage_url)

    candidate_pages.extend(
        search_candidate_pages(person["name"], person["institution_name"])
    )

    seen = set()
    for page_url in candidate_pages:
        if page_url in seen:
            continue
        seen.add(page_url)
        discovered = discover_photo_url(page_url, person["name"])
        if discovered:
            conn.execute(
                "UPDATE people SET photo_url = ?, homepage_url = ? WHERE id = ?",
                (discovered, page_url, person_id),
            )
            conn.commit()
            return {"photo_url": discovered}

    return {"photo_url": ""}


def fetch_conference_list(conn: sqlite3.Connection) -> List[Dict[str, Any]]:
    rows = conn.execute(
        """
        SELECT c.*,
               COUNT(r.id) AS role_count,
               COUNT(DISTINCT r.person_id) AS people_count,
               COUNT(DISTINCT r.institution_id) AS institution_count
        FROM conferences c
        LEFT JOIN roles r ON r.conference_id = c.id
        GROUP BY c.id
        ORDER BY c.year DESC, c.acronym ASC
        """
    ).fetchall()
    return [row_to_dict(row) for row in rows]


def fetch_conference_detail(conn: sqlite3.Connection, conference_id: str) -> Optional[Dict[str, Any]]:
    conference = conn.execute("SELECT * FROM conferences WHERE id = ?", (conference_id,)).fetchone()
    if not conference:
        return None

    role_rows = conn.execute(
        """
        SELECT r.id, r.role_type, r.source_url, r.source_snippet, r.confidence_score,
               p.id AS person_id, p.name AS person_name, p.title, p.homepage_url, p.homepage_title,
               p.research_interests, p.bio_summary, p.dblp_url, p.semantic_scholar_url,
               i.id AS institution_id, i.name AS institution_name, i.country AS institution_country,
               i.homepage_url AS institution_homepage_url
        FROM roles r
        JOIN people p ON p.id = r.person_id
        JOIN institutions i ON i.id = r.institution_id
        WHERE r.conference_id = ?
        ORDER BY r.role_type, p.name
        """,
        (conference_id,),
    ).fetchall()

    grouped_roles: Dict[str, List[Dict[str, Any]]] = {}
    for row in role_rows:
        payload = row_to_dict(row)
        payload["homepage_url"] = sanitize_homepage_url(
            payload.get("homepage_url", ""),
            payload.get("person_name", ""),
            payload.get("institution_name", ""),
        )
        grouped_roles.setdefault(payload["role_type"], []).append(payload)

    institution_rows = conn.execute(
        """
        SELECT i.id, i.name, i.homepage_url, COUNT(r.id) AS role_count
        FROM roles r
        JOIN institutions i ON i.id = r.institution_id
        WHERE r.conference_id = ?
        GROUP BY i.id
        ORDER BY role_count DESC, i.name ASC
        """,
        (conference_id,),
    ).fetchall()

    return {
        **row_to_dict(conference),
        "roles": grouped_roles,
        "institutions": [row_to_dict(row) for row in institution_rows],
    }


def fetch_person_detail(conn: sqlite3.Connection, person_id: str) -> Optional[Dict[str, Any]]:
    person = conn.execute(
        """
        SELECT p.*, i.name AS institution_name, i.country AS institution_country, i.homepage_url AS institution_homepage_url
        FROM people p
        JOIN institutions i ON i.id = p.institution_id
        WHERE p.id = ?
        """,
        (person_id,),
    ).fetchone()
    if not person:
        return None

    roles = conn.execute(
        """
        SELECT r.role_type, r.source_url, r.source_snippet, r.confidence_score,
               c.id AS conference_id, c.name AS conference_name, c.acronym, c.year, c.official_url
        FROM roles r
        JOIN conferences c ON c.id = r.conference_id
        WHERE r.person_id = ?
        ORDER BY c.year DESC, c.acronym ASC
        """,
        (person_id,),
    ).fetchall()

    return {
        **row_to_dict(person),
        "homepage_url": sanitize_homepage_url(
            person["homepage_url"],
            person["name"],
            person["institution_name"],
        ),
        "roles": [row_to_dict(row) for row in roles],
    }


def fetch_institution_detail(conn: sqlite3.Connection, institution_id: str) -> Optional[Dict[str, Any]]:
    institution = conn.execute("SELECT * FROM institutions WHERE id = ?", (institution_id,)).fetchone()
    if not institution:
        return None

    aliases = conn.execute(
        "SELECT alias FROM institution_aliases WHERE institution_id = ? ORDER BY alias ASC",
        (institution_id,),
    ).fetchall()

    people = conn.execute(
        """
        SELECT p.id, p.name, p.title, p.homepage_url, p.research_interests,
               COUNT(r.id) AS role_count
        FROM people p
        LEFT JOIN roles r ON r.person_id = p.id
        WHERE p.institution_id = ?
        GROUP BY p.id
        ORDER BY role_count DESC, p.name ASC
        """,
        (institution_id,),
    ).fetchall()

    conferences = conn.execute(
        """
        SELECT c.id, c.name, c.acronym, c.year, r.role_type, COUNT(r.id) AS role_count
        FROM roles r
        JOIN conferences c ON c.id = r.conference_id
        WHERE r.institution_id = ?
        GROUP BY c.id, r.role_type
        ORDER BY c.year DESC, c.acronym ASC, r.role_type ASC
        """,
        (institution_id,),
    ).fetchall()

    return {
        **row_to_dict(institution),
        "aliases": [row["alias"] for row in aliases],
        "people": [row_to_dict(row) for row in people],
        "conference_roles": [row_to_dict(row) for row in conferences],
    }


def build_overview(conn: sqlite3.Connection) -> Dict[str, Any]:
    counts = conn.execute(
        """
        SELECT
          (SELECT COUNT(*) FROM conferences) AS conference_count,
          (SELECT COUNT(*) FROM people) AS people_count,
          (SELECT COUNT(*) FROM institutions) AS institution_count,
          (SELECT COUNT(*) FROM roles) AS role_count
        """
    ).fetchone()

    top_roles = conn.execute(
        """
        SELECT role_type, COUNT(*) AS total
        FROM roles
        GROUP BY role_type
        ORDER BY total DESC, role_type ASC
        """
    ).fetchall()

    top_institutions = conn.execute(
        """
        SELECT i.id, i.name, COUNT(r.id) AS total
        FROM roles r
        JOIN institutions i ON i.id = r.institution_id
        GROUP BY i.id
        ORDER BY total DESC, i.name ASC
        LIMIT 5
        """
    ).fetchall()

    return {
        "counts": row_to_dict(counts),
        "top_roles": [row_to_dict(row) for row in top_roles],
        "top_institutions": [row_to_dict(row) for row in top_institutions],
    }


def search_all(conn: sqlite3.Connection, query: str) -> Dict[str, Any]:
    like_query = "%" + query.lower() + "%"

    conferences = conn.execute(
        """
        SELECT id, name, acronym, year, field
        FROM conferences
        WHERE lower(name) LIKE ? OR lower(acronym) LIKE ? OR lower(field) LIKE ?
        ORDER BY year DESC, acronym ASC
        LIMIT 10
        """,
        (like_query, like_query, like_query),
    ).fetchall()

    people = conn.execute(
        """
        SELECT p.id, p.name, p.title, i.name AS institution_name
        FROM people p
        JOIN institutions i ON i.id = p.institution_id
        WHERE lower(p.name) LIKE ? OR lower(p.research_interests) LIKE ? OR lower(i.name) LIKE ?
        ORDER BY p.name ASC
        LIMIT 10
        """,
        (like_query, like_query, like_query),
    ).fetchall()

    institutions = conn.execute(
        """
        SELECT id, name, country
        FROM institutions
        WHERE lower(name) LIKE ?
        ORDER BY name ASC
        LIMIT 10
        """,
        (like_query,),
    ).fetchall()

    return {
        "conferences": [row_to_dict(row) for row in conferences],
        "people": [row_to_dict(row) for row in people],
        "institutions": [row_to_dict(row) for row in institutions],
    }


class AppHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, directory=str(FRONTEND_DIR), **kwargs)

    def send_json(self, payload: Dict[str, Any], status: int = 200) -> None:
        content = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        path = parsed.path

        if path.startswith("/api/"):
            self.handle_api(path, parse_qs(parsed.query))
            return

        if path == "/":
            self.path = "/index.html"

        super().do_GET()

    def handle_api(self, path: str, query: Dict[str, List[str]]) -> None:
        conn = get_connection()
        try:
            if path == "/api/overview":
                self.send_json(build_overview(conn))
                return

            if path == "/api/conferences":
                self.send_json({"items": fetch_conference_list(conn)})
                return

            if path.startswith("/api/conferences/"):
                conference_id = path.split("/api/conferences/", 1)[1]
                payload = fetch_conference_detail(conn, conference_id)
                if payload is None:
                    self.send_json({"error": "Conference not found"}, 404)
                else:
                    self.send_json(payload)
                return

            if path.startswith("/api/people/"):
                person_tail = path.split("/api/people/", 1)[1]
                if person_tail.endswith("/photo"):
                    person_id = person_tail[: -len("/photo")]
                    self.send_json(get_person_photo(conn, person_id))
                    return
                if person_tail.endswith("/homepage"):
                    person_id = person_tail[: -len("/homepage")]
                    self.send_json(get_person_homepage(conn, person_id))
                    return

                person_id = person_tail
                payload = fetch_person_detail(conn, person_id)
                if payload is None:
                    self.send_json({"error": "Person not found"}, 404)
                else:
                    self.send_json(payload)
                return

            if path.startswith("/api/institutions/"):
                institution_id = path.split("/api/institutions/", 1)[1]
                payload = fetch_institution_detail(conn, institution_id)
                if payload is None:
                    self.send_json({"error": "Institution not found"}, 404)
                else:
                    self.send_json(payload)
                return

            if path == "/api/search":
                search_query = query.get("q", [""])[0].strip()
                self.send_json(search_all(conn, search_query) if search_query else {"conferences": [], "people": [], "institutions": []})
                return

            self.send_json({"error": "Unknown API endpoint"}, 404)
        finally:
            conn.close()


def main() -> None:
    initialize_database()
    server = ThreadingHTTPServer(("127.0.0.1", 8765), AppHandler)
    print("ConfLink app running on http://127.0.0.1:8765")
    server.serve_forever()


if __name__ == "__main__":
    main()
