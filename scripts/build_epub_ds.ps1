# Carpeta donde están los MD normalizados y la portada
$InputDir = "..\traducido_normalizado"

# Carpeta de salida
$OutputDir = "..\epub"
New-Item -ItemType Directory -Force -Path $OutputDir | Out-Null

# Archivos de salida
$EpubOut = Join-Path $OutputDir "El_amanecer_de_Lingao.epub"

# Portada
$CoverImage = Join-Path $InputDir "portada_3.jpg"

# Metadatos
$Titulo = "El amanecer de Lingao 0.1.9"
$Idioma = "es"
$Autor = "Xiao Feng"

# Archivos Markdown en el orden correcto
$MarkdownFiles = @(
    (Join-Path $InputDir "000-portada.md"),
    (Join-Path $InputDir "001-legal.md"),
    (Join-Path $InputDir "01-setting_sail_traducido_clean_renumerado.md"),
    (Join-Path $InputDir "02-new_world_traducido_clean_renumerado.md"),
    (Join-Path $InputDir "03-new_society_traducido_clean_renumerado.md"),
    (Join-Path $InputDir "04-new_australia_traducido_clean_renumerado.md")
)

# Validaciones
foreach ($file in $MarkdownFiles) {
    if (-not (Test-Path $file)) {
        throw "No existe el archivo Markdown: $file"
    }
}

if (-not (Test-Path $CoverImage)) {
    throw "No existe la imagen de portada: $CoverImage"
}

# Borrar EPUB anterior si existe
if (Test-Path $EpubOut) {
    Remove-Item $EpubOut
}

Write-Host "Generando EPUB..."
Write-Host "Entrada:"
foreach ($file in $MarkdownFiles) {
    Write-Host " - $file"
}
Write-Host "Portada: $CoverImage"

pandoc `
    $MarkdownFiles `
    -o "$EpubOut" `
    --metadata title="$Titulo" `
    --metadata author="$Autor" `
    --metadata lang="$Idioma" `
    --epub-cover-image="$CoverImage" `
    --toc `
    --toc-depth=2 `
    --split-level=2

Write-Host ""
Write-Host "EPUB generado en:"
Write-Host $EpubOut