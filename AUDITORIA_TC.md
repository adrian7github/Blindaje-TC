# CALC-TC | Auditoría interna del cálculo nominal

30 de diciembre de 2026. Revisión documental y numérica.

## Verificación del espesor instalado

Se guarda el valor real en milímetros. Para los parámetros positivos de Archer, la base crece con el espesor y el exponente es negativo. La transmisión disminuye. Si el espesor x supera el extremo gráfico L, en el mismo material homogéneo y con las mismas condiciones se tiene

    T K B(x) ≤ T K B(L)

Si el extremo satisface P, también lo satisface el espesor mayor bajo esas hipótesis. En caso contrario la cota es insuficiente para decidir. El extremo empleado en la comprobación conservadora se indica en el procedimiento. Los 3 mm de plomo y 300 mm de concreto estándar son límites gráficos adoptados por el software. El usuario puede registrar un espesor mayor. Cero o campo vacío omiten la evaluación. Una equivalencia exacta entre materiales sigue requiriendo datos de transmisión en el intervalo correspondiente.

## Fuentes y parámetros

- [NCRP 147 (2004)](https://www.aapm.org/pubs/protected_files/NCRP/NCRP_Report_147_AAPM.pdf), §§ 4.1.1–4.1.3. Objetivo P en mGy/sem, distancia al punto ocupado en m y ocupación T. U = 1 en el modelo de barreras secundarias. Transmisión requerida = mín(1, P/(T K)).
- § 5.6, ec. 5.6. CTDI periférico normalizado, mAs por rotación, longitud y pitch. Cabeza y cuerpo emplean 0,00009 y 0,0003 por cm.
- Ecs. 5.10a y 5.10b. DLP total por examen, factor 1,2 solo en cuerpo. El factor 1,4 del ejemplo de estudios repetidos con contraste no se aplica de nuevo al DLP total.
- § 5.6.2. Ruta de mapa con lectura local en µGy por rotación, escalada por mAs y convertida a mGy semanales. Se evita aplicar de nuevo el inverso del cuadrado de la distancia. Confirmar normalización y geometría del fabricante.
- Ec. A.2 y figuras A.2 y A.3, pp. 123–124. Los 12 coeficientes de plomo y concreto a 120 y 140 kVp coinciden con los publicados.
- [Edwards (2025), tabla 4](https://doi.org/10.1007/s13246-024-01494-x). Se cotejaron los 18 coeficientes para acero 302, vidrio plano y placa de yeso. Solo dispersión del paciente, sin fuga. Los máximos simulados empleados son 30, 200 y 100 mm. Estas alternativas no acreditan por sí solas el blindaje completo.

## Reproducción con Python 3 y Node.js

    python -m unittest test_motor test_ladrillo test_mortero
    python auditoria_tc.py

| Control | Resultado |
|---|---|
| Pruebas unitarias | 16 de 16 |
| Comparaciones con Python por versión HTML | 288 de 288 |
| Monotonía e inversión por versión HTML | 1.010 muestras |
| Bisección en Python | 404 muestras |

Se sustituyó el rechazo de 3,2 mm por la comprobación explícita de 3,2, 4 y 10 mm de plomo y 1.000 mm de concreto, conservando controles para entradas negativas y no finitas. Los 288 casos combinan dos tensiones, tres rutas, cuatro conjuntos de distancia, ocupación y objetivo, dos materiales y seis espesores. Se repiten los mismos escenarios en el editor y la versión autónoma. La inversa analítica y la bisección comparten el modelo físico.

| Caso del repositorio | K (mGy/sem) | B | Plomo (mm) | Concreto (mm) |
|---|---:|---:|---:|---:|
| CTDI | 3,090756 | 0,00647091 | 1,334830 | 119,620542 |
| DLP | 5,124000 | 0,00390320 | 1,532029 | 132,670203 |
| Mapa de prueba | 3,000000 | 0,00666667 | 1,323423 | 118,852816 |
| Ejercicio OIEA del repositorio | 1,642667 | 0,01217532 | 1,098956 | 103,387439 |

Solo el kerma se usa como control del ejercicio OIEA. Las pruebas de ladrillo y mortero verifican interpolación, sin validar una mezcla real.

## Alcance pendiente

Confirmar carga y datos del equipo, clasificación, distancias, ocupación, composición, densidad, continuidad, juntas, huecos y penetraciones. Para trayectorias oblicuas indicar la distancia total al punto ocupado. Un muro hueco no equivale automáticamente al mismo espesor de concreto estándar. Esta revisión interna no certifica una instalación ni sustituye la revisión independiente y el levantamiento radiométrico. Quedan fuera de la verificación integral de extremo a extremo los escenarios, equivalencias, interfaz y PDF.
