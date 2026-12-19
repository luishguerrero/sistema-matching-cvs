# Evaluación con 8 hojas de vida ficticias etiquetadas

### Sistema de reglas

| Criterio | Exactitud | Precisión | Sensibilidad |
|---|---|---|---|
| Experiencia ≥ 3 años | 0.75 | 1.00 | 0.71 |
| Posgrado | 0.62 | 0.83 | 0.71 |
| Decisión apto / no apto | 0.50 | 0.50 | 0.50 |
| Habilidades (por habilidad) | — | 1.00 | 1.00 |

Matriz de la decisión: 2 aptos aceptados, 2 aptos rechazados, 2 no aptos aceptados, 2 no aptos rechazados.

Error medio en años de experiencia: 1.50. Pares (apto, no apto) bien ordenados por puntaje: 0.31.

### Modelo local `qwen3.8:27b` (RAG)

| Criterio | Exactitud | Precisión | Sensibilidad |
|---|---|---|---|
| Experiencia ≥ 3 años | 1.00 | 1.00 | 1.00 |
| Posgrado | 0.88 | 0.88 | 1.00 |
| Decisión apto / no apto | 0.75 | 0.67 | 1.00 |
| Habilidades (por habilidad) | — | 1.00 | 1.00 |

Matriz de la decisión: 4 aptos aceptados, 0 aptos rechazados, 2 no aptos aceptados, 2 no aptos rechazados.

Citas que apuntan a un fragmento existente: 1.00. Respuestas sin citas: 0. Respuestas sin veredicto legible: 0. Tiempo medio: 4.5 s por hoja de vida.

### Detalle por caso

| Archivo | Apto (etiqueta) | Reglas | Modelo local | Puntaje |
|---|---|---|---|---|
| val_01_paula_nieto.docx | sí | no cumple | avanzar | 0.300 |
| val_02_ricardo_lara.docx | sí | no cumple | avanzar | 0.209 |
| val_03_monica_paez.docx | no | cumple | avanzar | 0.688 |
| val_04_hernan_cruz.docx | sí | cumple | avanzar | 0.685 |
| val_05_julia_mora.docx | no | no cumple | no avanzar | 0.384 |
| val_06_sara_quintero.docx | no | cumple | no avanzar | 0.683 |
| val_07_tomas_beltran.docx | sí | cumple | avanzar | 0.646 |
| val_08_elena_cardenas.docx | no | no cumple | avanzar | 0.615 |
