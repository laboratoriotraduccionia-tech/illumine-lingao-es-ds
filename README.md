# El amanecer de Lingao (临高启明) – Traducción al Español

Traducción no oficial al español de la novela web china **临高启明 (Lingao Qiming)**.

---

## 📌 Sobre el proyecto

Este proyecto tiene como objetivo:

* Traducir la novela al español
* Mantener nombres propios en pinyin
* Preservar coherencia terminológica
* Generar versiones EPUB para lectura

---

## 📚 Fuente

Este proyecto se basa en:

* Archivos en chino del repositorio:
  https://github.com/lpi/illuminelingao2

---

## ⚙️ Metodología

Pipeline de procesamiento:

1. Traducción automática mediante DeepSeek API
2. División del texto en bloques por párrafos
3. Guardado de bloques traducidos y archivo final
4. Post-procesamiento automático
5. Normalización estructural para EPUB
6. Revisión manual

El script principal usa el modelo `deepseek-chat` mediante una API compatible con OpenAI.

La clave de API debe estar configurada como variable de entorno:

```powershell
$env:DEEPSEEK_API_KEY="clave_API"
```

---

## 🛠️ Requisitos

### 🔹 Software

* Python 3.10+
* Pandoc (para generar EPUB)

### 🔹 Python

Instalar dependencias:

```bash
pip install requests
pip install openai
```

---

## 🚀 Uso

### 1. Traducción con DeepSeek

```powershell
python .\scripts\traducir_libro_ds.py
```

### 2. Post-proceso

```bash
python .\scripts\normalizar_traduccion_ds.py <carpeta_o_archivo>
```

Este paso:

* limpia texto basura
* aplica reemplazos consistentes
* detecta chino residual 

---

### 3. Normalización para EPUB

```bash
python .\scripts\normalizar_traduccion_ds.py <carpeta_o_archivo>
```

Este script:

* renumera capítulos
* elimina duplicaciones

---

### 4. Generar EPUB

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\build_epub_ds.ps1
```

Requiere:

* Pandoc instalado
* Archivos organizados en `capitulos_espanol/`

---

## 📂 Estructura

* `capitulos_espanol/` → capítulos traducidos
* `scripts/` → pipeline de procesamiento
* `epub/` → versiones generadas

---

## ⚠️ Aviso legal

* Traducción **no oficial**
* Sin fines comerciales
* Todos los derechos pertenecen al autor original

---

## 🔗 Estado

Trabajo en progreso 🚧

---

## 🤝 Contribuciones

Se aceptan sugerencias, correcciones y mejoras.
