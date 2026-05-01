import ollama
import sys
from PyPDF2 import PdfReader


def extract_text_from_pdf(file_path: str) -> str:
    """
    Extrae el texto completo de un archivo PDF iterando sus páginas.

    Args:
        file_path: Ruta al archivo PDF (absoluta o relativa).

    Returns:
        Texto concatenado de todas las páginas del documento.

    Raises:
        SystemExit: Si el archivo no existe o no puede ser leído.
    """
    try:
        reader = PdfReader(file_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text()
        return text
    except Exception as e:
        print(f"Error al leer el PDF: {e}")
        sys.exit(1)


def generate_summary(text: str, model: str = "qwen2.5:14b") -> None:
    """
    Genera un resumen ejecutivo estructurado vía Ollama con salida en streaming.

    Trunca el texto de entrada a 25,000 caracteres para evitar overflow del
    contexto. El resumen se imprime directamente en stdout conforme se genera.

    Args:
        text:  Texto extraído del PDF a resumir.
        model: Nombre del modelo Ollama a usar (default: qwen2.5:14b).
    """
    system_prompt = (
        "Eres un analista técnico experto. Tu tarea es leer el texto provisto "
        "y generar un Resumen Ejecutivo profesional en ESPAÑOL. "
        "Estructura la respuesta con: 1. Objetivo Principal, 2. Puntos Clave, "
        "3. Implicaciones Técnicas y 4. Conclusión/Acciones Recomendadas."
    )

    # Limitar entrada para no exceder la ventana de contexto de 32k tokens
    prompt = f"DOCUMENTO:\n{text[:25000]}\n\n--- Genera el resumen ejecutivo ahora:"

    print(f"--- Iniciando Inferencia con {model} ---\n")
    print("-" * 30)

    try:
        stream = ollama.generate(
            model=model,
            system=system_prompt,
            prompt=prompt,
            stream=True,
            options={
                "num_ctx": 32000,
                "temperature": 0.3,  # Bajo para minimizar alucinaciones en texto técnico
            },
        )

        for chunk in stream:
            content = chunk["response"]
            print(content, end="", flush=True)

        print("\n" + "-" * 30)
        print("--- Resumen completado exitosamente ---")

    except Exception as e:
        print(f"\nError crítico durante la inferencia: {e}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python resumidor.py ruta/al/documento.pdf")
    else:
        pdf_path = sys.argv[1]
        raw_text = extract_text_from_pdf(pdf_path)
        generate_summary(raw_text)
