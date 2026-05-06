from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Iterable


FIXED_REPLACEMENTS = {
    # nombres / autores
    "得不偿失": "Debuchangshi",
    "Dé no compensa lo perdido": "Debuchangshi",
    "Dé bù chángshī": "Debuchangshi",
    "Chang Shede": "Chang Shide",
    "Chang Shi de": "Chang Shide",
    "Chang Shi'de": "Chang Shide",
    "常师德": "Chang Shide",
    "张应宸": "Zhang Yingchen",
    "文德嗣": "Wen Desi",
    "萧子山": "Xiao Zishan",
    "王洛宾": "Wang Luobin",
    "高举": "Gao Ju",
    "文总": "Wen Zong",
    "高老爷": "señor Gao",
    "从天降鹰": "Cong Tian Jiang Ying",

    # nombres recurrentes nuevos
    "高青": "Gao Qing",
    "展无涯": "Zhan Wuya",
    "常凯申": "Chang Kaishen",
    "席亚洲": "Xi Yazhou",
    "姜野": "Jiang Ye",
    "北炜": "Bei Wei",
    "冉耀": "Ran Yao",
    "林深河": "Lin Shenhe",
    "郭逸": "Guo Yi",
    "利玛窦": "Matteo Ricci",

    # formas medio híbridas frecuentes
    "王工": "ingeniero Wang",
    "汪老大": "jefe Wang",
    "王头儿": "jefe Wang",

    "保镖": "guardaespaldas",
    "大量": "gran cantidad",
    "感应": "detección",  # o "inducción", según contexto
    "琐碎": "trivialidades",

    # lugares
    "临高": "Lingao",
    "雷州": "Leizhou",
    "广州": "Guangzhou",
    "海南": "Hainan",
    "台湾": "Taiwan",
    "儋州": "Danzhou",

    "Lin Shen河": "Lin Shenhe",
    "楠": "nanmu",

    # términos del libro
    "穿越众": "viajeros temporales",
    "红楼梦": "Sueño en el pabellón rojo",
    "常某": "yo, Chang",
    "Chang Mou": "yo, Chang",

    # términos / objetos / conceptos recurrentes
    "司马": "Sima",
    "拉羊头": "colgar cabeza de oveja",
    "人民币": "renminbi",
    "煤油树": "árbol del queroseno",
    "竹桐": "tungo de bambú",
    "臭油桐": "tungo hediondo",
    "黄连木": "pistacho chino",
    "五连发": "fusil de repetición de cinco disparos",
    "双环": "Shuanghuan",
    "天蚕宝甲": "armadura de seda celestial",
    "大量缝合线": "gran cantidad de hilo de sutura",
    "敷贴": "apósitos",
    "消毒液等等": "desinfectante, etcétera",
    "玻璃管注射器": "jeringas de vidrio",
    "纱布": "gasa",
    "防风打火机": "encendedor a prueba de viento",
    "...": "…",
    "Wen Zong": "jefe Wen",
    "jefe Gao": "señor Gao",
    "Jefe Gao": "señor Gao",
    "gran jefe Gao": "señor Gao",
    "Gran jefe Gao": "señor Gao",
    "Cantón": "Guangzhou",
    "Boni": "Borneo",
    "director Wen": "jefe Wen",
    "Director Wen": "jefe Wen",
    "gerente Wen": "jefe Wen",
    "Gerente Wen": "jefe Wen",
    "gran señor Gao": "señor Gao",
    "Gran señor Gao": "señor Gao",
    "viajeros del tiempo": "viajeros temporales",
    "viajeros interestelares": "viajeros temporales",

    # residuos detectados en 02-new_world
    "吴南海": "Wu Nanhai",
    "Wu南海": "Wu Nanhai",

    "独孤求婚": "Dugu Qiuhun",
    "Dugu求婚": "Dugu Qiuhun",

    "李迪": "Li Di",
    "Li迪": "Li Di",

    "夸克": "Kuake",

    "临江天籁": "Linjiang Tianlai",
    "百仞滩": "Bairentan",
    "紫珍齋": "Casa Zizhen",
    "四方平定巾": "sifang pingding jin",

    "苟家庄": "aldea de Gou",
    "第113章 aldea de Gou（三）": "Capítulo 113: Aldea de Gou III",
    "第113章 苟家庄（三）": "Capítulo 113: Aldea de Gou III",

    "lo劝阻ó": "lo disuadió",
    "te安排amos": "te asignamos",
    "su宗旨": "su propósito",
    "y对抗": "y enfrentarse a",
    "Cualquier小事": "Cualquier detalle",
    "jóvenes强壮": "jóvenes fuertes",
    "cuadros骨干": "cuadros principales",
    "más淫蕩": "más lascivos",
    "más淫荡": "más lascivos",
    "más磨合": "más rodaje",
    "línea de construcción稳健": "línea de construcción prudente y estable",

    "familiares穿越军": "familiares del ejército de los viajeros temporales",
    "régimen穿越": "régimen de los viajeros temporales",
    "línea general穿越": "línea general de los viajeros temporales",
    "grupo穿越": "grupo de viajeros temporales",
    "los穿越jantes": "los viajeros temporales",
    "grupo 穿越": "grupo de viajeros temporales",
    "穿越军": "ejército de los viajeros temporales",
    "穿越": "viaje temporal",

    "visitas de慰問": "visitas de apoyo",
    "artículos de慰問": "artículos de apoyo",
    "慰問": "apoyo",

    "天然呆": "chica despistada",
    "de磨合": "de adaptación mutua",
    "磨合": "adaptación mutua",

    # residuos detectados en 03-new_society
    "丰城轮": "barco Fengcheng",
    "Elbarco Fengcheng": "El barco Fengcheng",

    "倭铅": "zinc japonés",

    "储备 talento": "reservar talento",
    "para储备 talento": "para reservar talento",

    "cura初步": "cura preliminar",
    "lo否决ó": "lo rechazó",
    "la壮观 escena": "la escena imponente",
    "su处置 privada": "su disposición privada",

    "娘子军": "ejército femenino",
    "azul幻境": "azul ilusión",
    "danza形体": "danza corporal",
    "御家人": "gokenin",
    "microorganismos恐怖": "microorganismos aterradores",
    "Bacillus戴氏": "Bacillus de Dai",
    "抢救无效": "reanimación fallida",
    "dirigía无形中": "dirigía de forma imperceptible",
    "木耳": "oreja de madera",
    "billetes de流通": "billetes en circulación",
    "fue rápidamente淘汰": "fue rápidamente descartada",
    "primero清查": "primero inspeccionó",
    "comandante游击": "comandante guerrillero",
    "片仔癀": "Pian Zai Huang",
    "Compañía特许联营": "Compañía de Franquicia Asociada",
    "la电信 de Lingao": "Telecomunicaciones de Lingao",
    "los留守人员": "el personal de retaguardia",
    "石碌": "Shilu",
    "移民屯垦": "migración y colonización agrícola",
    "son realmente精锐": "son realmente tropas de élite",
    "绿石": "piedra verde",
    "frases连贯": "frases coherentes",
    "también锻炼aba": "también entrenaba",
    "闺隆": "guilong",
    "随意mente": "libremente",
    "espacios预留": "espacios reservados",
    "pocos骨干": "pocos cuadros principales",
    "征粮的学问": "El arte de requisar grano",
    "# 第447章 El arte de requisar grano": "# Capítulo 447: El arte de requisar grano",
    "# 第447章 征粮的学问": "# Capítulo 447: El arte de requisar grano",
    "\"¡No denuncien!\"否决ó": "\"¡No denuncien!\", rechazó",
    "否决ó": "rechazó",
    "la电信 de Lin'gao": "Telecomunicaciones de Lingao",
    "la电信 de Lingao": "Telecomunicaciones de Lingao",
    "电信": "telecomunicaciones",
        # residuos detectados en 04-new_australia
    "# 第704章 炮击东涌": "# Capítulo 704: Bombardeo de Dongchong",
    "第704章 炮击东涌": "Capítulo 704: Bombardeo de Dongchong",
    "炮击东涌": "Bombardeo de Dongchong",

    "# 第2108章 骚乱": "# Capítulo 2108: Disturbios",
    "第2108章 骚乱": "Capítulo 2108: Disturbios",
    "Capítulo 2108: 骚乱": "Capítulo 2108: Disturbios",
    "骚乱": "disturbios",

    "三七": "70/30",
    "临运": "Transporte de Lingao",
    "主体": "base principal",
    "主张": "proponían",
    "代理": "agentes",
    "公示": "publicación oficial",
    "分散": "dispersados",
    "分析": "analizó",
    "可怕的": "terrible",
    "宅男": "otaku",
    "实体": "estructura formal",
    "抽分": "impuesto comercial",
    "改良": "modificado",
    "论证": "evaluación",
    "锻炼": "entrenado",
    "镖局": "agencia de escoltas",
    "这些小聪明": "esas pequeñas astucias",

    "delegación de慰劳 (consuelo)": "delegación de apoyo",
    "paquetes de慰劳 (consuelo)": "paquetes de apoyo",
    "actividad de慰劳 (consuelo)": "actividad de apoyo",
    "慰劳 (consuelo)": "apoyo",
    "慰劳": "apoyo",

    "dinastía黎": "dinastía Lê",
    "黎 posterior": "Lê posterior",
    "黎 del Norte": "Lê del Norte",
    "gran dinastía黎": "gran dinastía Lê",

    "conKuake穷": "con Kuake Qiong",
    "Kuake穷": "Kuake Qiong",

    "同年": "misma promoción imperial",
    "同一乡": "misma tierra natal",
    "神器 (herramienta divina)": "artefacto prodigioso",
    "神器": "artefacto prodigioso",
}

BAD_LINES_PATTERNS = [
    r"^\s*Aquí está la traducción al español:?\s*$",
    r"^\s*Claro, aquí está la traducción:?\s*$",
    r"^\s*Aquí tienes la traducción:?\s*$",
    r"^\s*Here is the translation:?\s*$",
    r"^\s*Return only the final translated text\.?\s*$",
]

KNOWN_TITLES = {
    "常师德对其指控的答辩": "La defensa de Chang Shide ante las acusaciones",
    "对其指控的答辩": "La defensa ante las acusaciones",
    "若干大结局": "Varios finales alternativos",
    "张应宸的关于新道教的同人": "Zhang Yingchen sobre el nuevo taoísmo",
    "的关于新道教的同人": "sobre el nuevo taoísmo",
    "临高启明演义版楔子": "Prólogo en versión novelada de Illumine Lingao",
    "启明演义版楔子": "Prólogo en versión novelada de Illumine Lingao",
}

IGNORE_RESIDUALS = {
    "众",
    "世纪",
    "人民币",
    "轮",
    "驳",
    "渔",
    "登",
    "艇",
    "杂",
    "正",
    "田",
    "米",
    "福",
    "计",
    "气",
    "炁",
}

GLOSSARY_NOISE_TERMS = [
    "Debuchangshi",
    "viajeros temporales",
    "yo, Chang",
    "Chang Shide",
    "Wen Desi",
    "Xiao Zishan",
    "Wang Luobin",
    "Gao Ju",
    "Gao Qing",
    "Zhan Wuya",
    "Chang Kaishen",
    "Xi Yazhou",
    "Jiang Ye",
    "Bei Wei",
    "Ran Yao",
    "Lin Shenhe",
    "Guo Yi",
    "Matteo Ricci",
    "Lingao",
    "Leizhou",
    "Guangzhou",
    "Hainan",
    "Taiwan",
    "Danzhou",
    "Wen Zong",
    "señor Gao",
    "Sueño en el pabellón rojo",
]

CHAPTER_TITLE_RE = re.compile(
    r"^\s*第\s*([0-9０-９一二三四五六七八九十百千]+)\s*章\s*[:：]?\s*(.+?)\s*$"
)


def chinese_num_to_int(s: str) -> str:
    s = s.strip()
    fw_map = str.maketrans("０１２３４５６７８９", "0123456789")
    s = s.translate(fw_map)

    if s.isdigit():
        return s

    mapping = {
        "零": 0, "一": 1, "二": 2, "三": 3, "四": 4,
        "五": 5, "六": 6, "七": 7, "八": 8, "九": 9,
        "十": 10, "百": 100, "千": 1000
    }

    if s == "十":
        return "10"

    total = 0
    try:
        if "千" in s:
            parts = s.split("千")
            left = mapping.get(parts[0], 1) if parts[0] else 1
            total += left * 1000
            s = parts[1]

        if "百" in s:
            parts = s.split("百")
            left = mapping.get(parts[0], 1) if parts[0] else 1
            total += left * 100
            s = parts[1]

        if "十" in s:
            parts = s.split("十")
            left = mapping.get(parts[0], 1) if parts[0] else 1
            total += left * 10
            s = parts[1]

        if s:
            total += mapping[s]

        return str(total) if total > 0 else s
    except Exception:
        return s


def remove_code_fences(text: str) -> str:
    text = text.replace("```markdown", "")
    text = text.replace("```md", "")
    text = text.replace("```", "")
    return text

def remove_html_chapter_comments(text: str) -> str:
    text = re.sub(r"^\s*<!--\s*INICIO:.*?-->\s*$", "", text, flags=re.MULTILINE)
    text = re.sub(r"^\s*<!--\s*FIN:.*?-->\s*$", "", text, flags=re.MULTILINE)
    return text

def remove_bad_lines(text: str) -> str:
    lines = text.splitlines()
    cleaned = []
    for line in lines:
        if any(re.match(pat, line.strip(), flags=re.IGNORECASE) for pat in BAD_LINES_PATTERNS):
            continue
        cleaned.append(line)
    return "\n".join(cleaned)


def apply_fixed_replacements(text: str) -> str:
    for src, dst in FIXED_REPLACEMENTS.items():
        text = text.replace(src, dst)
    return text

def show_residual_contexts(text: str, residuals: list[str], width: int = 45) -> None:
    for r in residuals:
        print(f"\n[CONTEXTO] {r}")
        for m in re.finditer(re.escape(r), text):
            start = max(0, m.start() - width)
            end = min(len(text), m.end() + width)
            snippet = text[start:end].replace("\n", " ")
            print("...", snippet, "...")

def normalize_known_parentheses(text: str) -> str:
    text = re.sub(r"雷州\s*[（(]\s*Leizhou\s*[）)]", "Leizhou", text, flags=re.IGNORECASE)
    text = re.sub(r"临高\s*[（(]\s*Lingao\s*[）)]", "Lingao", text, flags=re.IGNORECASE)
    text = re.sub(r"穿越众\s*[（(]\s*viajeros temporales\s*[）)]", "viajeros temporales", text, flags=re.IGNORECASE)
    text = re.sub(r"文\s*[（(]\s*Wen\s*[）)]", "Wen", text, flags=re.IGNORECASE)
    return text


def normalize_chapter_titles(text: str) -> str:
    lines = text.splitlines()
    out = []

    for line in lines:
        stripped = line.strip()
        m = CHAPTER_TITLE_RE.match(stripped)
        if m:
            num_raw = m.group(1)
            title_raw = m.group(2).strip()

            num = chinese_num_to_int(num_raw)
            title = KNOWN_TITLES.get(title_raw, title_raw)

            for src, dst in FIXED_REPLACEMENTS.items():
                title = title.replace(src, dst)

            line = f"Capítulo {num}: {title}"

        out.append(line)

    return "\n".join(out)


def remove_glossary_noise_lines(text: str) -> str:
    lines = text.splitlines()
    cleaned = []

    for line in lines:
        stripped = line.strip()

        if not stripped:
            cleaned.append(line)
            continue

        if stripped.startswith("#") or stripped.startswith("Capítulo"):
            cleaned.append(line)
            continue

        hits = sum(1 for term in GLOSSARY_NOISE_TERMS if term in stripped)
        if hits >= 4:
            continue

        cleaned.append(line)

    return "\n".join(cleaned)


def simplify_title_line(s: str) -> str:
    s = s.strip()
    s = re.sub(r"^#+\s*", "", s)
    s = s.rstrip(".:： ")
    s = re.sub(r"\s+", " ", s)
    return s.lower()

def normalize_duplicate_title_lines(text: str) -> str:
    lines = text.splitlines()
    out = []
    last_title = None
    blank_after_title = False

    for line in lines:
        stripped = line.strip()
        simplified = simplify_title_line(stripped)

        is_title = simplified.startswith("capítulo ")

        if is_title:
            if last_title and simplified == last_title:
                continue
            out.append(line)
            last_title = simplified
            blank_after_title = False
            continue

        if stripped == "":
            out.append(line)
            if last_title:
                blank_after_title = True
            continue

        if blank_after_title:
            simplified_current = simplify_title_line(stripped)
            if simplified_current == last_title:
                blank_after_title = False
                continue

        out.append(line)

        if stripped:
            if not is_title and not stripped.startswith("#"):
                last_title = None
                blank_after_title = False

    return "\n".join(out)

def normalize_spacing(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = "\n".join(line.rstrip() for line in text.splitlines())
    return text.strip() + "\n"


def detect_remaining_chinese(text: str) -> list[str]:
    found = sorted(set(re.findall(r"[\u4e00-\u9fff]+", text)))
    return [x for x in found if x not in IGNORE_RESIDUALS]


def split_residuals(residuals: list[str]) -> tuple[list[str], list[str]]:
    simple = []
    problematic = []

    for r in residuals:
        # Si es corto, suele ser nombre, lugar o término simple
        if len(r) <= 4:
            simple.append(r)
        else:
            problematic.append(r)

    return simple, problematic


def classify_file(simple: list[str], problematic: list[str]) -> str:
    if not simple and not problematic:
        return "OK"
    if problematic:
        return "REVISAR"
    return "OBSERVAR"


def postprocess_translation(text: str) -> tuple[str, list[str], list[str], str]:
    text = remove_html_chapter_comments(text)
    text = remove_code_fences(text)
    text = remove_bad_lines(text)
    text = apply_fixed_replacements(text)
    text = normalize_known_parentheses(text)
    text = normalize_chapter_titles(text)
    text = remove_glossary_noise_lines(text)
    text = normalize_duplicate_title_lines(text)
    text = normalize_spacing(text)

    remaining = detect_remaining_chinese(text)
    simple, problematic = split_residuals(remaining)
    status = classify_file(simple, problematic)

    return text, simple, problematic, status


def output_path_for_file(p: Path, output_dir: Path | None) -> Path:
    if output_dir is None:
        return p.with_name(f"{p.stem}_clean{p.suffix}")
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir / f"{p.stem}_clean{p.suffix}"


def process_file(path: str | Path, output_dir: Path | None = None) -> Path:
    p = Path(path)
    text = p.read_text(encoding="utf-8")

    cleaned, simple, problematic, status = postprocess_translation(text)

    out_path = output_path_for_file(p, output_dir)
    out_path.write_text(cleaned, encoding="utf-8")

    print(f"[{status}] Archivo limpio: {out_path}")

    if simple:
        print("[OBSERVACION] Residuos simples:")
        for item in simple:
            print(" -", item)

    if problematic:
        print("[REVISAR] Frases sin traducir o bloque problemático:")
        for item in problematic:
            print(" -", item)

    if not simple and not problematic:
        print("[OK] No quedó chino residual.")

    if simple or problematic:
        show_residual_contexts(cleaned, simple + problematic)
        
    return out_path


def iter_input_files(path: Path) -> Iterable[Path]:
    if path.is_file():
        if path.suffix.lower() == ".md":
            yield path
        return

    if path.is_dir():
        for p in sorted(path.glob("*.md")):
            yield p


def main() -> None:
    parser = argparse.ArgumentParser(description="Postprocesa traducciones Markdown.")
    parser.add_argument("path", help="Archivo .md o carpeta")
    parser.add_argument(
        "--output-dir",
        default=None,
        help="Carpeta de salida opcional para los _clean.md",
    )
    args = parser.parse_args()

    target = Path(args.path)
    if not target.exists():
        raise FileNotFoundError(f"No existe la ruta: {target}")

    output_dir = Path(args.output_dir) if args.output_dir else None

    files = list(iter_input_files(target))
    if not files:
        raise FileNotFoundError("No se encontraron archivos .md para procesar.")

    for f in files:
        process_file(f, output_dir=output_dir)


if __name__ == "__main__":
    main()