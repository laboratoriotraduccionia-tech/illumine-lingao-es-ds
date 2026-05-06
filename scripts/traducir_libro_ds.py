import csv
import os
import time
from pathlib import Path
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DEEPSEEK_API_KEY"],
    base_url="https://api.deepseek.com"
)

# Carpeta donde están los TXT chinos ya extraídos
CARPETA_ENTRADA = Path(r"..\merged")

# Carpeta donde se guardarán las traducciones finales
CARPETA_SALIDA_FINAL = Path(r"..\traducido_deepseek")

# Carpeta donde se guardarán los bloques traducidos
CARPETA_BLOQUES = Path(r"..\bloques_deepseek")

CARPETA_SALIDA_FINAL.mkdir(parents=True, exist_ok=True)
CARPETA_BLOQUES.mkdir(parents=True, exist_ok=True)

prompt_sistema = """
Eres un traductor profesional de chino a español.

Tu tarea es traducir al español el texto chino recibido.

Reglas obligatorias:
- No copies el texto chino original.
- La salida debe estar en español natural, claro y fiel.
- No dejes caracteres chinos en la salida, salvo casos estrictamente necesarios.
- Preserva la estructura Markdown.
- Conserva encabezados, listas, citas, cursivas, negritas y separadores Markdown.
- Conserva los saltos de párrafo.
- Conserva comillas y diálogos.
- No agregues explicaciones ni comentarios.
- No envuelvas la respuesta en bloques de código.
- No agregues ``` al inicio ni al final.
- Los nombres propios chinos deben quedar en pinyin, sin traducir su significado.
- No separes el pinyin con espacios internos: 文德嗣 debe ser Wen Desi, no Wen De Si.

Usa estas traducciones fijas adicionales:

高青 = Gao Qing
高纤 = Gao Xian
高弟 = Gao Di
高露洁 = Gao Lujie
高常 = Gao Chang
高举 = Gao Ju
阎管事 = administrador Yan
杨公公 = eunuco Yang
杨天梁 = Yang Tianliang
小杨公公 = joven eunuco Yang
高时明 = Gao Shiming
北炜 = Bei Wei
王工 = ingeniero Wang
赵教头 = instructor Zhao
文总 = jefe Wen
高家 = familia Gao / casa Gao, según contexto
高宅 = residencia Gao
广州分舵 = base de Guangzhou
广州分部 = filial de Guangzhou
执委会 = Comité Ejecutivo
东厂 = Dongchang
佛郎机 = folangji / portugueses, según contexto
澳洲老爷 = señores australianos
穿越众 = viajeros temporales
身契 = contrato de servidumbre
收房 = tomar como concubina
家法 = disciplina doméstica
背主 = traicionar al amo
"""

# Precios DeepSeek aproximados usados en tus pruebas
precio_entrada_por_millon = 0.14
precio_salida_por_millon = 0.28


def dividir_por_parrafos(texto: str, max_chars: int = 8000) -> list[str]:
    """
    Divide el texto en bloques de hasta max_chars,
    intentando cortar siempre en límites de párrafo.
    """
    parrafos = texto.splitlines(keepends=True)

    bloques = []
    bloque_actual = ""

    for parrafo in parrafos:
        if len(parrafo) > max_chars:
            if bloque_actual.strip():
                bloques.append(bloque_actual)
                bloque_actual = ""
            bloques.append(parrafo)
            continue

        if len(bloque_actual) + len(parrafo) <= max_chars:
            bloque_actual += parrafo
        else:
            if bloque_actual.strip():
                bloques.append(bloque_actual)
            bloque_actual = parrafo

    if bloque_actual.strip():
        bloques.append(bloque_actual)

    return bloques


def contiene_chino(texto: str) -> bool:
    return any("\u4e00" <= c <= "\u9fff" for c in texto)


def traducir_bloque(bloque: str, numero_bloque: int, total_bloques: int):
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": prompt_sistema},
            {
                "role": "user",
                "content": (
                    "TRADUCIR AL ESPAÑOL EL SIGUIENTE TEXTO CHINO.\n"
                    "NO DEVOLVER EL TEXTO CHINO ORIGINAL.\n"
                    "LA RESPUESTA DEBE ESTAR EN ESPAÑOL.\n\n"
                    f"Bloque {numero_bloque} de {total_bloques}:\n\n"
                    f"{bloque}"
                )
            }
        ],
        temperature=0.1
    )

    return response


def procesar_archivo(archivo_entrada: Path):
    print("\n" + "=" * 80)
    print(f"Procesando archivo: {archivo_entrada.name}")

    texto = archivo_entrada.read_text(encoding="utf-8", errors="ignore")

    # Reemplazo para evitar falso positivo con 六四
    texto = texto.replace("六四级", "第六十四级")

    print(f"Caracteres del archivo: {len(texto):,}")

    bloques = dividir_por_parrafos(texto, max_chars=8000)

    print(f"Cantidad de bloques: {len(bloques)}")
    for i, bloque in enumerate(bloques, start=1):
        print(f"  Bloque {i}: {len(bloque):,} caracteres")

    carpeta_bloques_archivo = CARPETA_BLOQUES / archivo_entrada.stem
    carpeta_bloques_archivo.mkdir(parents=True, exist_ok=True)

    archivo_salida_final = CARPETA_SALIDA_FINAL / f"{archivo_entrada.stem}_traducido.md"

    traducciones = []

    total_prompt_tokens = 0
    total_completion_tokens = 0
    total_tokens = 0
    tiempo_total = 0

    for i, bloque in enumerate(bloques, start=1):
        print(f"\nTraduciendo {archivo_entrada.name} - bloque {i}/{len(bloques)}...")
        print(f"Caracteres del bloque: {len(bloque):,}")

        inicio = time.perf_counter()

        try:
            response = traducir_bloque(bloque, i, len(bloques))

        except Exception as e:
            archivo_error = carpeta_bloques_archivo / f"bloque_{i:03d}_ERROR_original.md"
            archivo_error.write_text(bloque, encoding="utf-8")

            print(f"ERROR en bloque {i} de {archivo_entrada.name}")
            print(e)
            print(f"Guardé el bloque problemático en: {archivo_error}")

            return {
                "archivo": archivo_entrada.name,
                "ok": False,
                "bloques_traducidos": len(traducciones),
                "bloques_totales": len(bloques),
                "prompt_tokens": total_prompt_tokens,
                "completion_tokens": total_completion_tokens,
                "total_tokens": total_tokens,
                "tiempo": tiempo_total,
            }

        fin = time.perf_counter()
        duracion = fin - inicio
        tiempo_total += duracion

        traduccion = response.choices[0].message.content

        if contiene_chino(traduccion):
            print(f"ADVERTENCIA: el bloque {i} contiene caracteres chinos residuales.")

        archivo_bloque = carpeta_bloques_archivo / f"bloque_{i:03d}_traducido.md"
        archivo_bloque.write_text(traduccion, encoding="utf-8")

        traducciones.append(traduccion)

        usage = response.usage

        prompt_tokens = usage.prompt_tokens or 0
        completion_tokens = usage.completion_tokens or 0
        tokens = usage.total_tokens or 0

        total_prompt_tokens += prompt_tokens
        total_completion_tokens += completion_tokens
        total_tokens += tokens

        costo_estimado = (
            prompt_tokens / 1_000_000 * precio_entrada_por_millon
            + completion_tokens / 1_000_000 * precio_salida_por_millon
        )

        print(f"OK bloque {i}")
        print(f"Tiempo: {duracion:.2f} segundos / {duracion / 60:.2f} minutos")
        print(f"Prompt tokens: {prompt_tokens:,}")
        print(f"Completion tokens: {completion_tokens:,}")
        print(f"Total tokens: {tokens:,}")
        print(f"Costo estimado bloque: USD {costo_estimado:.6f}")

        # Pausa breve para no mandar llamadas demasiado pegadas
        time.sleep(0.5)

    texto_final = "\n\n".join(traducciones).strip()
    archivo_salida_final.write_text(texto_final, encoding="utf-8")

    costo_total_estimado = (
        total_prompt_tokens / 1_000_000 * precio_entrada_por_millon
        + total_completion_tokens / 1_000_000 * precio_salida_por_millon
    )

    print("\nTraducción final guardada en:")
    print(archivo_salida_final)

    print("\nResumen del archivo:")
    print(f"Bloques traducidos: {len(traducciones)}/{len(bloques)}")
    print(f"Tiempo total: {tiempo_total:.2f} segundos / {tiempo_total / 60:.2f} minutos")
    print(f"Prompt tokens: {total_prompt_tokens:,}")
    print(f"Completion tokens: {total_completion_tokens:,}")
    print(f"Tokens totales: {total_tokens:,}")
    print(f"Costo estimado: USD {costo_total_estimado:.6f}")

    return {
        "archivo": archivo_entrada.name,
        "ok": True,
        "bloques_traducidos": len(traducciones),
        "bloques_totales": len(bloques),
        "prompt_tokens": total_prompt_tokens,
        "completion_tokens": total_completion_tokens,
        "total_tokens": total_tokens,
        "tiempo": tiempo_total,
    }


def main():
    archivos_txt = sorted(CARPETA_ENTRADA.glob("*.md"))

    if not archivos_txt:
        print(f"No encontré archivos .md en: {CARPETA_ENTRADA}")
        return

    print(f"Archivos encontrados: {len(archivos_txt)}")

    resumenes = []

    for archivo in archivos_txt:
        # Evita retraducir si ya existe la salida final
        archivo_salida_final = CARPETA_SALIDA_FINAL / f"{archivo.stem}_traducido.md"

        if archivo_salida_final.exists():
            print(f"\nSaltando {archivo.name}: ya existe {archivo_salida_final.name}")
            continue

        resumen = procesar_archivo(archivo)
        resumenes.append(resumen)

    total_prompt = sum(r["prompt_tokens"] for r in resumenes)
    total_completion = sum(r["completion_tokens"] for r in resumenes)
    total_tokens = sum(r["total_tokens"] for r in resumenes)
    total_tiempo = sum(r["tiempo"] for r in resumenes)

    costo_total = (
        total_prompt / 1_000_000 * precio_entrada_por_millon
        + total_completion / 1_000_000 * precio_salida_por_millon
    )

    print("\n" + "=" * 80)
    print("RESUMEN GENERAL")
    print("=" * 80)
    print(f"Archivos procesados en esta corrida: {len(resumenes)}")
    print(f"Prompt tokens totales: {total_prompt:,}")
    print(f"Completion tokens totales: {total_completion:,}")
    print(f"Tokens totales: {total_tokens:,}")
    print(f"Tiempo total: {total_tiempo:.2f} segundos / {total_tiempo / 60:.2f} minutos")
    print(f"Costo total estimado: USD {costo_total:.6f}")

    archivo_resumen = CARPETA_SALIDA_FINAL / "resumen_traduccion.csv"

    with archivo_resumen.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "archivo",
                "ok",
                "bloques_traducidos",
                "bloques_totales",
                "prompt_tokens",
                "completion_tokens",
                "total_tokens",
                "tiempo",
            ],
        )
        writer.writeheader()
        writer.writerows(resumenes)

    print(f"Resumen guardado en: {archivo_resumen}")

if __name__ == "__main__":
    main()