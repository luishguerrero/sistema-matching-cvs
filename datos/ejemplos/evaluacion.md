# Evaluación con 12 hojas de vida ficticias etiquetadas

### Sistema de reglas

| Criterio | Exactitud | Precisión | Sensibilidad |
|---|---|---|---|
| Experiencia ≥ 3 años | 1.00 | 1.00 | 1.00 |
| Posgrado | 1.00 | 1.00 | 1.00 |
| Decisión apto / no apto | 1.00 | 1.00 | 1.00 |
| Habilidades (por habilidad) | — | 1.00 | 1.00 |

Matriz de la decisión: 6 aptos aceptados, 0 aptos rechazados, 0 no aptos aceptados, 6 no aptos rechazados.

Error medio en años de experiencia: 0.00. Pares (apto, no apto) bien ordenados por puntaje: 0.94.

### Modelo local `qwen3.8:27b` (RAG)

| Criterio | Exactitud | Precisión | Sensibilidad |
|---|---|---|---|
| Experiencia ≥ 3 años | 1.00 | 1.00 | 1.00 |
| Posgrado | 1.00 | 1.00 | 1.00 |
| Decisión apto / no apto | 1.00 | 1.00 | 1.00 |
| Habilidades (por habilidad) | — | 1.00 | 1.00 |

Matriz de la decisión: 6 aptos aceptados, 0 aptos rechazados, 0 no aptos aceptados, 6 no aptos rechazados.

Citas que apuntan a un fragmento existente: 1.00. Respuestas sin citas: 0. Respuestas sin veredicto legible: 0. Tiempo medio: 4.7 s por hoja de vida.

### Detalle por caso

| Archivo | Apto (etiqueta) | Reglas | Modelo local | Puntaje |
|---|---|---|---|---|
| cv_ficticio_01_ana_rojas.docx | sí | cumple | avanzar | 0.730 |
| cv_ficticio_02_carlos_mejia.docx | no | no cumple | no avanzar | 0.566 |
| cv_ficticio_03_laura_gomez.docx | no | no cumple | no avanzar | 0.689 |
| cv_ficticio_04_pedro_lopez.docx | no | no cumple | no avanzar | 0.457 |
| cv_ficticio_05_sofia_ramirez.docx | sí | cumple | avanzar | 0.897 |
| cv_ficticio_06_andres_castro.docx | sí | cumple | avanzar | 0.655 |
| cv_ficticio_07_valentina_ortiz.docx | no | no cumple | no avanzar | 0.604 |
| cv_ficticio_08_jorge_perez.docx | sí | cumple | avanzar | 0.742 |
| cv_ficticio_09_camila_vargas.docx | no | no cumple | no avanzar | 0.607 |
| cv_ficticio_10_diego_herrera.docx | sí | cumple | avanzar | 0.682 |
| cv_ficticio_11_natalia_rios.docx | sí | cumple | avanzar | 0.702 |
| cv_ficticio_12_mateo_suarez.docx | no | no cumple | no avanzar | 0.613 |
