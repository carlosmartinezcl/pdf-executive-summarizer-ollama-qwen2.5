# PDF Executive Summarizer (Ollama + Qwen 2.5)

Herramienta de ingeniería para la extracción y síntesis de documentos técnicos mediante modelos de lenguaje locales (LLMs). Optimizado para entornos Linux con aceleración de hardware.

## 🚀 Características

- **Inferencia en Tiempo Real:** Implementación de Streaming para visualización inmediata de resultados.
- **Privacidad Total:** Procesamiento 100% local en Ubuntu, sin envío de datos a nubes externas.
- **Arquitectura CPU+GPU:** Qwen 2.5:14b (~9GB) excede los 8GB de VRAM; Ollama ejecuta en CPU en esa configuración — verificado empíricamente.
- **Alta Fidelidad:** Uso de Qwen 2.5:14b para soporte nativo superior del español técnico. Alternativa `qwen2.5:7b` para aceleración GPU completa en equipos con 8GB VRAM.

---

## 🛠️ Requisitos del Sistema

| Componente | Mínimo | Recomendado |
|---|---|---|
| **SO** | Ubuntu 24.04 | Ubuntu 26.04 (Resolute Raccoon) - Kernel 7.0+ |
| **GPU** | NVIDIA RTX 3060 8GB | NVIDIA RTX 4070 (8GB VRAM) + Driver 580+ + CUDA 13 — con `qwen2.5:14b` ejecuta en CPU (modelo >8GB); GPU completa requiere >10GB VRAM |
| **RAM** | 16 GB | 32 GB |
| **Almacenamiento** | 15 GB libres | 20 GB libres (modelo + dependencias) |
| **Ollama** | v0.3+ | Última versión + `qwen2.5:14b` descargado |
| **Python** | 3.10+ | 3.12+ |

---

## 📦 Instalación

**1. Clona el repositorio y entra al directorio:**
```bash
cd ~/camfcode/resumidor-ejecutivo-ollama
```

**2. Crea y activa el entorno virtual:**
```bash
python -m venv ollama_env
source ollama_env/bin/activate
```

**3. Instala las dependencias de Python:**
```bash
python -m pip install ollama PyPDF2
```

**4. Descarga el modelo LLM (requiere Ollama instalado):**
```bash
ollama pull qwen2.5:14b
```

> **Nota:** El modelo `qwen2.5:14b` pesa ~9GB. La descarga requiere conexión estable. Una vez descargado, todo el procesamiento es local y offline.
>
> **Comportamiento en GPU de 8GB (verificado empíricamente):** El modelo supera la VRAM disponible, por lo que Ollama descarta la aceleración GPU y ejecuta íntegramente en CPU. El rendimiento es funcional pero más lento que en GPU. Para aceleración CUDA completa se necesitan >10GB de VRAM, o usar el modelo alternativo `qwen2.5:7b` (~4.7GB) que sí cabe en 8GB:
> ```bash
> ollama pull qwen2.5:7b
> ```

---

## 💻 Uso

Ejecuta el script apuntando a cualquier archivo PDF:

```bash
python resumidor.py "tu_documento.pdf"
```

**Ejemplo con ruta absoluta:**
```bash
python resumidor.py "/home/camf/documentos/informe_tecnico.pdf"
```

**Salida esperada:**
```
--- Iniciando Inferencia con qwen2.5:14b ---

------------------------------
1. Objetivo Principal
   [Contenido generado en streaming...]

2. Puntos Clave
   ...

3. Implicaciones Técnicas
   ...

4. Conclusión/Acciones Recomendadas
   ...
------------------------------
--- Resumen completado exitosamente ---
```

---

## 🔧 API / Funciones Principales

### `extract_text_from_pdf(file_path)`

Extrae todo el texto de un documento PDF página por página.

| Parámetro | Tipo | Descripción |
|---|---|---|
| `file_path` | `str` | Ruta absoluta o relativa al archivo PDF |

**Retorna:** `str` — Texto completo concatenado de todas las páginas.  
**Error:** Llama a `sys.exit(1)` si el archivo no existe o no es un PDF válido.

```python
texto = extract_text_from_pdf("informe.pdf")
print(texto[:500])  # Previsualizar primeros 500 caracteres
```

---

### `generate_summary(text, model="qwen2.5:14b")`

Envía el texto al modelo LLM vía Ollama y transmite el resumen ejecutivo en tiempo real.

| Parámetro | Tipo | Descripción |
|---|---|---|
| `text` | `str` | Texto extraído del PDF |
| `model` | `str` | Nombre del modelo Ollama (default: `qwen2.5:14b`) |

**Retorna:** `None` — El resumen se imprime directamente en stdout via streaming.

```python
# Alternativa con aceleración GPU completa en equipos con 8GB VRAM
generate_summary(texto, model="qwen2.5:7b")
```

---

## ⚙️ Configuración Técnica

Los parámetros de inferencia se ajustan directamente en `resumidor.py` dentro de `ollama.generate()`:

| Parámetro | Valor Actual | Descripción |
|---|---|---|
| `num_ctx` | `32000` | Ventana de contexto en tokens |
| `temperature` | `0.3` | Creatividad (0=determinista, 1=creativo) |
| Límite de texto | `25000` chars | Truncado de entrada para evitar overflow |

> **Modelo y VRAM — comportamiento empírico:** `qwen2.5:14b` (~9GB cuantizado) excede los 8GB de VRAM de la RTX 4070. Ollama **no realiza offloading híbrido GPU+RAM** en esta configuración; descarta la GPU por completo y ejecuta en CPU. El resultado es funcional aunque más lento. Para aprovechar CUDA al 100% con 8GB de VRAM, usar `qwen2.5:7b` (~4.7GB) como alternativa, o disponer de una GPU con >10GB de VRAM para ejecutar `qwen2.5:14b` en GPU.

---

## 📊 Flujo de Datos

```mermaid
graph LR
    A[📄 PDF Input] --> B[extract_text_from_pdf]
    B --> C{¿Lectura OK?}
    C -->|Error| D[sys.exit 1]
    C -->|OK| E[text raw string]
    E --> F[Truncar a 25000 chars]
    F --> G[generate_summary]
    G --> H[ollama.generate stream=True]
    H --> I[Chunks GPU CUDA en tiempo real]
    I --> J[stdout print flush]
```

---

## 🗂️ Dependencias

| Librería | Versión | Propósito |
|---|---|---|
| `ollama` | ≥0.3 | Cliente Python para la API de Ollama |
| `PyPDF2` | ≥3.0 | Extracción de texto desde archivos PDF |
| `sys` | stdlib | Argumentos de línea de comandos y exit codes |

---

## ⚠️ Notas y Limitaciones

- **Límite de texto:** Solo se procesan los primeros 25,000 caracteres del PDF. Documentos muy largos serán truncados.
- **PDFs escaneados:** `PyPDF2` no soporta OCR. PDFs de imagen sin capa de texto retornarán string vacío.
- **Primera ejecución:** El modelo debe estar descargado previamente con `ollama pull qwen2.5:14b`. Sin modelo, la inferencia fallará con error de conexión.
- **Ejecución en CPU con 8GB VRAM:** Con `qwen2.5:14b` y 8GB de VRAM, Ollama ejecuta en CPU (verificado empíricamente). Usar `qwen2.5:7b` para activar aceleración GPU en esa configuración.
- **Ollama daemon:** El servicio Ollama debe estar corriendo (`ollama serve` o como systemd service) antes de ejecutar el script.
- **Encoding:** PDFs con caracteres especiales o fuentes embebidas pueden generar extracción incompleta.

---

## 🐛 Errores Comunes

| Error | Causa | Solución |
|---|---|---|
| `Error al leer el PDF` | Ruta incorrecta o PDF corrupto | Verificar la ruta con `ls -la` |
| `Connection refused` | Ollama no está corriendo | Ejecutar `ollama serve` en otra terminal |
| `model not found` | Modelo no descargado | Ejecutar `ollama pull qwen2.5:14b` |
| Inferencia lenta (esperado) | `qwen2.5:14b` supera 8GB VRAM, corre en CPU | Normal con esta GPU; usar `qwen2.5:7b` para aceleración GPU |
| Resumen vacío | PDF escaneado sin OCR | Usar herramienta OCR como `tesseract` previamente |

---

## 📁 Estructura del Proyecto

```
resumidor-ejecutivo-ollama/
├── resumidor.py          # Script principal
├── ollama_env/           # Entorno virtual Python
└── README.md             # Esta documentación
```
