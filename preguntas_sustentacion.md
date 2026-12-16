# 100 preguntas posibles en la sustentación del PVNA, de la más a la menos probable

Tesis: *Servicio web de noticias en lengua asháninka para mejorar el acceso a la información mediante síntesis de voz, texto y avatar: un presentador virtual para la comunicación de noticias*. Autores: Gianmarco Lavado y Piero Huayta. Asesor: Dr. David Mauricio.

La pregunta 1 es la más probable y la 100, la menos. **Ninguna es segura:** el orden es una estimación según lo que suele preguntarse en una sustentación y según los puntos débiles de esta tesis. Las cifras salen de la tesis y de `eval/results/*.json`. Las marcadas con ⚠ son las más incómodas: ensáyenlas en voz alta. Entre paréntesis, el tema de cada pregunta.

| Nivel | Preguntas | Qué tan probable |
|---|---|---|
| Casi seguras | 1–15 | Salen en casi cualquier sustentación o tocan el punto más débil de la tesis. Domínenlas todas. |
| Muy probables | 16–40 | Salen de lo que muestran en las diapositivas (cifras, arquitectura, adaptador, experimento). |
| Probables | 41–70 | Dependen del perfil del jurado (más técnico, más de investigación o más social). |
| Menos probables | 71–100 | Detalles técnicos finos; suelen salir solo si un jurado especialista profundiza. |

---

## Nivel 1 · Casi seguras (preguntas 1–15)

Salen en casi cualquier sustentación o tocan el punto más débil de la tesis. Domínenlas todas.

**1. Explíquenos en una frase cuál es la novedad.** *(Aporte)*
Una sola línea de tiempo, obtenida de las duraciones que produce el propio sintetizador, sincroniza a la vez la voz, el texto resaltado y la boca del avatar, y se entrega sin video, sin datos audiovisuales en asháninka y sin inferencia en el teléfono.

**2. ¿Cuál es el problema que resuelve su tesis?** *(Problema)*
Las comunidades asháninka apenas acceden a noticias en su lengua, y no existe un servicio que las produzca y las entregue en un formato oral y visual, adecuado a su tradición oral y a una conectividad limitada. Las piezas tecnológicas (traducción, síntesis de voz, avatares) existen por separado, para lenguas mayoritarias, con GPU y conexiones estables, y nadie las ha integrado para una lengua amazónica de bajos recursos.

**3. ⚠ ¿Por qué no hicieron el experimento con hablantes?** *(Objetivos y alcance)*
Porque trabajar con personas de un pueblo indígena requiere la aprobación de un comité de ética, consentimiento informado en su lengua, cuatro noticias revisadas por un hablante e ítems de comprensión redactados por hablantes. No quisimos inventar esos materiales. En su lugar, dejamos el software, el protocolo y el análisis listos y verificados con 200 réplicas simuladas.

**4. ¿Se cumplieron todos los objetivos?** *(Objetivos y alcance)*
OE1 a OE4 están completos. Del OE5 tenemos el protocolo diseñado y verificado con datos simulados, no sus resultados, porque aplicarlo requiere la aprobación del comité de ética y el trabajo de campo con la comunidad. Así lo planteamos desde el objetivo general.

**5. ¿Cuáles son las principales limitaciones?** *(Ética y limitaciones)*
Los recursos lingüísticos sin validar (alfabeto, numerales, siglas, reescritura del castellano, visemas), por lo que cifras y siglas se leen en castellano; la calidad limitada de la traducción; una sola voz de MMS sin ajustar; un avatar provisional no diseñado con la comunidad; una interfaz cuyos textos en asháninka esperan la traducción de un hablante; la medición solo en local y en perfil móvil simulado; y el experimento con hablantes aún por aplicar.

**6. ⚠ El título dice "mejorar el acceso a la información", pero no midieron eso. ¿No es una contradicción?** *(Objetivos y alcance)*
La tesis lo reconoce en la sección 6.7: el experimento mide la comprensión inmediata en una sesión controlada, no el acceso sostenido. Lo que la tesis establece es la condición previa: que existe un medio técnicamente viable de llevar noticias en asháninka, en formato oral y visual, a teléfonos con conectividad limitada. Medir el acceso sostenido exigiría un estudio longitudinal, que figura como trabajo futuro.

**7. ¿Cuáles son los trabajos futuros?** *(Ética y limitaciones)*
En orden de cercanía: (1) aplicar la evaluación perceptiva y el experimento tras el comité de ética, con un piloto previo; (2) medir en teléfonos Android de gama media y desplegar en la nube con HTTPS; (3) validar los recursos lingüísticos con lingüistas y hablantes y traducir la interfaz; (4) una métrica de sincronía válida para avatares estilizados; (5) una voz propia grabada con consentimiento y un avatar rediseñado con la comunidad; (6) mejorar la traducción con noticias revisadas; y (7) un estudio longitudinal de acceso sostenido y la extensión a otras lenguas amazónicas.

**8. ¿Existe algún trabajo que haga lo mismo?** *(Estado del arte)*
No encontramos ninguno que reúna traducción, voz, texto, avatar y operación con baja conectividad. Los sistemas multilingües cubren traducción y voz pero no la presentación; los presentadores virtuales cubren voz y avatar pero en lenguas mayoritarias y evaluados por aceptación; y los estudios de comprensión no usan voz sintética en una lengua amazónica. La contribución está en la integración, que la línea de tiempo hace posible.

**9. ¿Cómo diseñaron la validación?** *(Validación técnica)*
En tres niveles: una evaluación técnica del artefacto, completa; una evaluación perceptiva de la voz; y un experimento de comprensión. De estos dos últimos presentamos el protocolo y la verificación de sus instrumentos. Las métricas, metas y reglas de decisión se registraron con fecha antes de medir.

**10. ¿Por qué el asháninka y no otra lengua?** *(Problema)*
Reúne las tres condiciones del problema: es una lengua de bajos recursos computacionales (su principal corpus público tiene menos de 6000 oraciones y no tiene audio), su comunidad es de tradición oral, y vive en zonas de conectividad intermitente. Además, es una de las pocas lenguas amazónicas que ya tiene un modelo de voz público (MMS), lo que hacía viable el proyecto sin grabar un corpus.

**11. ⚠ El reconocedor y el sintetizador son de MMS. ¿No es circular medir uno con el otro?** *(Validación técnica)*
Sí, y lo decimos explícitamente: como comparten datos de entrenamiento, el CER de ida y vuelta mide la consistencia del canal (que entregamos al sintetizador lo que sabe pronunciar), no la inteligibilidad. La inteligibilidad solo puede medirse con oyentes, y para eso está la evaluación perceptiva del protocolo.

**12. ¿Probaron el funcionamiento sin conexión y en dispositivos sin GPU?** *(Validación técnica)*
Sin conexión, la aplicación abrió y reprodujo la noticia completa en los 9 casos probados, y los 25 eventos generados sin red llegaron sin duplicados. Con GPU, el avatar se dibujó a 60 fps, también con la CPU cuatro veces más lenta. Sin aceleración gráfica, el cliente pasó a imagen fija y conservó el audio y el texto. ⚠ Falta medir en un teléfono Android de gama media real: es el primer trabajo futuro técnico.

**13. ¿Cuáles son las tres brechas de investigación?** *(Estado del arte)*
(1) No existe una arquitectura completa para una lengua amazónica de bajos recursos; (2) no hay evidencia de que combinar voz, texto y avatar mejore la comprensión de sus hablantes; (3) no hay una forma de entregar noticias multimedia con conectividad limitada.

**14. ⚠ Si la traducción es mala, ¿para qué sirve el sistema?** *(Traducción)*
Por eso toda traducción se marca como automática sin revisar, nunca se publica castellano como si fuera asháninka y el experimento solo admite noticias revisadas por un hablante. La traducción es el eslabón más débil y es intercambiable: si mejora el traductor, mejora el sistema sin cambiar la arquitectura. Además, las noticias revisadas por hablantes podrían servir para mejorar la traducción.

**15. ¿Cuál es el objetivo general?** *(Objetivos y alcance)*
Desarrollar y validar técnicamente el PVNA, un servicio web que adquiere noticias en castellano, las traduce al asháninka y las presenta en el teléfono con voz, texto resaltado y avatar sincronizados por una línea de tiempo derivada del propio sintetizador, sin GPU y con conectividad limitada, y dejar diseñado y verificado el protocolo para evaluarlo con hablantes nativos.

---

## Nivel 2 · Muy probables (preguntas 16–40)

Salen de lo que muestran en las diapositivas (cifras, arquitectura, adaptador, experimento).

**16. ¿Qué hace el adaptador ortográfico?** *(Lengua y ortografía)*
Convierte el texto canónico a la ortografía del modelo con seis reglas (k → qu ante e/i, k → c, b → v, ñ → ny, tz → ts, z → s), quita tildes y puntuación y registra la correspondencia carácter a carácter, para no perder la sincronía.

**17. ¿Cuánto mejoró el adaptador?** *(Lengua y ortografía)*
Las palabras con caracteres que el modelo descarta bajaron del 52,95 % al 3,77 %. En la prueba de ida y vuelta, el CER bajó de 0,150 a 0,059 (−61 %). Fue el factor decisivo: pesó más que el modelo de voz.

**18. ⚠ ¿Las reglas lingüísticas las validó un hablante?** *(Lengua y ortografía)*
No todas. Cada regla tiene un estado: validada, candidata del corpus o supuesto pendiente de un lingüista. Los supuestos están marcados, las candidatas solo se usan si la configuración lo permite y cada oración que las usa queda marcada. Además, cada oración guarda la huella SHA-256 de los recursos con que se procesó. La regla del proyecto es no inventar datos del asháninka.

**19. ¿Por qué 64 participantes?** *(Experimento)*
Por un análisis de potencia por simulación con el mismo modelo de análisis: para un efecto d = 0,5 de C3 frente a C1, con un 6 % de abandono, 64 participantes dan una potencia de 0,80 con α = 0,05. ⚠ Los contrastes consecutivos son menores y pueden tener menos potencia, por eso el tamaño se recalculará con la varianza de un piloto.

**20. ¿Cómo es el diseño del experimento de comprensión?** *(Experimento)*
Intra-sujeto, con cuatro condiciones: C1 texto, C2 voz, C3 voz y texto resaltado, C4 voz, texto y avatar. Cada participante recibe cuatro noticias revisadas por un hablante, una por condición, en el orden que fija un cuadrado latino de Williams 4 × 4 a partir de su código anónimo. Cada participante es su propio control.

**21. ⚠ ¿El mapa de visemas lo validó un lingüista?** *(Aporte)*
No. Es un mapa provisional inspirado en la correspondencia fonema-visema de las revisiones (Alshahrani y Maashi, 2024; Jiang et al., 2024) y está marcado como pendiente de validación. Su huella viaja en cada pista, así que si un lingüista lo corrige, el cambio es declarativo y se regeneran las pistas sin tocar el código.

**22. ¿Por qué incluir un avatar? ¿No basta con la voz?** *(Problema)*
La evidencia de otros dominios sugiere que un rostro sintético mejora la comprensión del habla (Shan et al., 2022). Pero no lo damos por hecho: el avatar es una condición separada (C4) y el contraste C4 − C3 mide si añade algo. Además, el avatar es opcional: si el teléfono no puede dibujarlo, se reemplaza por una imagen fija y la voz y el texto siguen.

**23. ¿Por qué no usaron un método de cabeza parlante moderno, como Wav2Lip o uno con NeRF o Gaussian Splatting?** *(Estado del arte)*
Porque se entrenan sobre todo con videos en inglés y chino, requieren GPU y producen video, que es costoso de transmitir con conexión intermitente. No hay datos audiovisuales en asháninka para entrenarlos. Nuestro enfoque toma la boca de las duraciones del sintetizador, entrega audio y una pista JSON y corre en CPU.

**24. ¿Cómo saben que esas duraciones son correctas?** *(Aporte)*
Verificamos en cada síntesis que la suma de las duraciones reproduce exactamente la longitud del audio (256 muestras por trama). En la medición formal coincidió trama a trama en 50 de 50 oraciones. Por definición, son las duraciones que produjeron el audio.

**25. ¿Cuál fue el desfase entre la boca y el sonido?** *(Validación técnica)*
Sobre 40 clips, la boca se adelanta 10,8 ms en el agregado. Sumando el error del reloj del navegador, el desfase total estimado es de 26 ms en régimen y de 55 ms al arrancar el audio, ambos bajo la meta de 80 ms. El resaltado del texto tuvo 15,9 ms en el p95 y cubrió el 100 % de los fragmentos.

**26. ¿Qué calidad tiene la traducción?** *(Traducción)*
Sobre 200 oraciones de desarrollo, un chrF++ de 26,39 (26,32 con los lotes de cuatro que usa el sistema). La tesis de BiTAM reporta 24,50 en el conjunto de prueba oficial; no son comparables porque son conjuntos distintos. Es una calidad limitada, en línea con lo que documenta AmericasNLP.

**27. ¿Qué es BiTAM y quién lo desarrolló?** *(Traducción)*
Es el traductor castellano → asháninka desarrollado por E. M. F. Bayes Enriquez y C. A. Torres Tineo en una tesis paralela del grupo. Adapta NLLB-200 de 1300 millones de parámetros con adaptadores LoRA y de cuello de botella. Nosotros lo integramos; no lo entrenamos.

**28. ¿Cuál es la pregunta de investigación?** *(Problema)*
¿Cómo presentar noticias en asháninka mediante voz sintética, texto y un avatar sincronizados, de modo que se consuman en un teléfono con conectividad limitada y sin GPU, y cómo evaluar con sus hablantes el aporte de cada canal a la comprensión?

**29. ¿Cuáles son los objetivos específicos?** *(Objetivos y alcance)*
OE1, revisar la literatura e identificar brechas; OE2, diseñar la arquitectura y la línea de tiempo; OE3, implementar el servidor, el traductor aparte y la PWA; OE4, validar técnicamente con metas fijadas antes de medir; OE5, diseñar y verificar con datos simulados el protocolo con hablantes.

**30. ¿Qué es exactamente el PVNA?** *(Objetivos y alcance)*
El Presentador Virtual de Noticias en Asháninka: un servicio web que toma noticias de TV Perú, las traduce con BiTAM, normaliza su ortografía, las sintetiza con la voz MMS del asháninka y las presenta en una aplicación web progresiva con voz, texto resaltado y un avatar 3D, también sin conexión.

**31. ¿Cuáles son sus contribuciones?** *(Objetivos y alcance)*
Cuatro: (1) la línea de tiempo única que sincroniza voz, texto y avatar sin video, sin datos audiovisuales en asháninka y sin GPU; (2) una cadena de texto con reglas explícitas y un adaptador ortográfico que permite usar un modelo de voz multilingüe sin reentrenarlo; (3) un artefacto reproducible que funciona sin conexión e integra el experimento; y (4) una evaluación técnica con metas registradas antes de medir, más el protocolo verificado con hablantes.

**32. Describan la arquitectura.** *(Arquitectura)*
Nueve componentes en tres bloques. Un servidor por lotes (adquisición, traducción, normalización, síntesis, línea de tiempo, empaquetado, servicio web); en el centro, la línea de tiempo; y un cliente, una PWA con caché sin conexión y un reproductor con avatar y texto sincronizado en las condiciones C1–C4.

**33. ¿Por qué precomputar por lotes en lugar de sintetizar en vivo?** *(Arquitectura)*
Porque la síntesis en vivo no cumple la meta: su TTFA p95 fue de 2357 ms con un cliente y de 8559 ms con ocho. Sirviendo archivos empaquetados, fue de 44 ms y 66 ms. El modo por lotes convierte un costo que crece con la audiencia en uno que crece con el número de noticias. La síntesis en vivo queda como respaldo.

**34. ⚠ Si no hicieron el experimento, ¿qué significa que lo "verificaron"?** *(Experimento)*
Que probamos el instrumento, no el efecto. Con participantes sintéticos que recorren la API real, la asignación quedó balanceada en ciclos de 16, 32 y 48 participantes, los reenvíos no crearon duplicados y, en 200 réplicas de 32 participantes, el IC 95 % cubrió el efecto verdadero en el 94,5 %, 94,5 % y 95,5 % de los casos, como se espera de un análisis bien calibrado. El kit de escucha recuperó los valores verdaderos con 30 oyentes simulados. Si el efecto existe con la magnitud supuesta, el análisis podrá detectarlo.

**35. ¿Por qué un formato oral y no solo texto traducido?** *(Problema)*
Porque la comunidad es de tradición oral y la alfabetización es desigual: un medio solo escrito es insuficiente. Precisamente el experimento compara el texto solo (C1) con la voz (C2) para medir cuánto aporta el canal oral.

**36. ⚠ El avatar no fue diseñado con la comunidad. ¿No es un riesgo?** *(Ética y limitaciones)*
Sí, y lo tratamos como tal. La literatura muestra que la audiencia objetó la falta de emoción y el acento de una presentadora con IA (Ndlovu, 2024) y que la imagen influye en la credibilidad (Chen et al., 2025). Por eso el avatar es provisional, es la primera variable que la evaluación con hablantes debe examinar (la escala de aceptabilidad lo permite) y su rediseño junto con la comunidad figura como trabajo futuro.

**37. ¿Qué medidas éticas tomaron?** *(Ética y limitaciones)*
Un aviso visible de que la voz y el avatar son sintéticos y de la licencia no comercial; ningún dato personal en eventos, respuestas ni exportaciones (un verificador de privacidad lo comprueba y detectó un dato personal inyectado como control negativo); toda traducción marcada como automática; reglas sin validar marcadas como tales; y el consentimiento y los ítems de comprensión se dejan para el comité de ética y un hablante, sin inventarlos. Las decisiones sobre datos, voces y representación en el avatar corresponden a la comunidad, según CARE.

**38. ¿Por qué es importante resolver este problema?** *(Problema)*
Por tres razones: la información llega mejor en la lengua propia y por canales orales (Harris et al., 2025; Valdivia-Gago et al., 2026); la traducción automática hacia estas lenguas aún es limitada, por lo que un servicio debe distinguir lo automático de lo revisado; y la IA puede erosionar los conocimientos indígenas, lo que exige gobernanza de datos (CARE) y avisar que la voz es sintética.

**39. ¿Cómo hicieron la revisión de la literatura?** *(Estado del arte)*
Buscamos y seleccionamos estudios de 2022 a 2026 sobre acceso a la información de pueblos indígenas, traducción, síntesis de voz para lenguas de bajos recursos, avatares con sincronía labial, presentadores virtuales y ética. Los comparamos en una tabla según los elementos que integra el PVNA (Tabla 2) y de ahí formulamos tres brechas. La tesis tiene 58 referencias.

**40. ¿Qué problema de ortografía encontraron?** *(Lengua y ortografía)*
El corpus mezcla ortografías (la misma palabra con ⟨b⟩ y ⟨v⟩, ⟨tz⟩ y ⟨ts⟩), y el modelo de voz MMS se entrenó con otra ortografía, sin ⟨k⟩, ⟨b⟩, ⟨ñ⟩ ni ⟨z⟩. Su tokenizador descartaba esas letras en silencio, así que más de la mitad de las palabras del corpus se pronunciaban mal sin que nada avisara.

---

## Nivel 3 · Probables (preguntas 41–70)

Dependen del perfil del jurado (más técnico, más de investigación o más social).

**41. ¿De dónde salen esas duraciones?** *(Aporte)*
VITS, la arquitectura del modelo MMS, tiene un predictor de duraciones que decide cuántas tramas de audio corresponden a cada símbolo de entrada antes de generar el audio. Un gancho en el código captura esas duraciones en cada síntesis, en lugar de descartarlas.

**42. ¿Por qué insisten en "metas fijadas antes de medir"?** *(Validación técnica)*
Para no ajustar las metas a los resultados. Ninguna meta se cambió tras ver los datos, y cada resultado se guarda en un JSON versionado con el commit, el equipo y las semillas. Así los resultados, e incluso su ausencia, son auditables.

**43. ¿Qué es el CER de ida y vuelta y qué resultado obtuvieron?** *(Validación técnica)*
Sintetizamos una oración, la transcribimos con el reconocedor de MMS y medimos la tasa de error de caracteres frente al texto original. En 200 oraciones de prueba, MMS con adaptador obtuvo 0,052 frente a 0,229 de eSpeak NG con voz castellana (−77 %); la precisión por palabra fue de 64,7 % frente a 5,1 %.

**44. ⚠ SyncNet no distinguió el avatar sincronizado de un control desplazado. ¿Eso no invalida la sincronía?** *(Validación técnica)*
Sugiere que SyncNet, entrenada con rostros reales, no se transfiere a un avatar estilizado de seis canales de boca. La sincronía queda respaldada por construcción (el error de dibujo está acotado por un cuadro) y por el desfase agregado sobre 40 clips, no por una métrica perceptual externa. Lo reconocemos como amenaza a la validez interna, y desarrollar una métrica válida para avatares estilizados figura como trabajo futuro.

**45. ¿Qué es una PWA y por qué la eligieron frente a una app nativa?** *(Arquitectura)*
Una aplicación web progresiva se instala desde el navegador y funciona sin conexión gracias a un service worker. No requiere tienda de aplicaciones ni versiones por sistema operativo, y su carga inicial es de solo 31,9 KB.

**46. ¿Cómo funciona sin conexión?** *(Arquitectura)*
Un service worker escrito a mano precarga la interfaz, pide el catálogo a la red primero y sirve manifiestos, tiempos, audio y avatar desde la caché. Como el reproductor pide el audio por rangos y la caché guarda archivos completos, el propio service worker construye la respuesta 206, así que la reproducción y los saltos funcionan igual sin red. Los eventos generados sin red se guardan en una cola y se envían al volver la conexión.

**47. ¿Por qué no usan GPU en el servidor?** *(Arquitectura)*
Porque la síntesis en CPU tiene un factor de tiempo real de 0,19 a 0,25 (más rápida que tiempo real), suficiente en modo por lotes. Empaquetar 50 noticias diarias toma unos 2,4 minutos, así que bastaría una máquina virtual de 2 vCPU y 2 GB sin GPU.

**48. ¿Cuánto pesa la aplicación y cuántos datos consume?** *(Validación técnica)*
La interfaz inicial pesa 31,9 KB comprimida. Hasta el primer audio se transfieren como máximo 0,12 MB en C1–C3 y 2,83 MB en C4, que incluye el avatar. El audio son unos 194 KB por minuto, un 97 % menos que los 7,5 MB de un minuto de video de 480p.

**49. ¿Qué tan rápido llega el primer audio?** *(Validación técnica)*
En el servidor, 44 ms en el p95 con un cliente y 66 ms con ocho, en modo por lotes. En el cliente, con perfil móvil y caché fría, 73,5 ms en el p95. La meta era menos de 2 s. El hueco entre oraciones fue de 20,1 ms gracias a dos reproductores alternados.

**50. ⚠ La comparación con el video de 480p, ¿la midieron?** *(Validación técnica)*
No: la cifra de 7,5 MB por minuto es un cálculo, no una medición de punta a punta, y así lo indicamos en la tesis y en la exposición. Los 194 KB del audio sí son medidos.

**51. ¿Qué tipo de investigación es?** *(Objetivos y alcance)*
Una investigación aplicada de diseño y construcción de un artefacto: se propone una arquitectura, se implementa, se valida técnicamente con métricas definidas antes de medir y se deja diseñado un experimento intra-sujeto para la validación con usuarios.

**52. ¿Qué entienden por "lengua de bajos recursos"?** *(Problema)*
Una lengua que carece de los corpus de texto, de audio y paralelos que requieren los modelos neuronales (Bhushan et al., 2025). En el asháninka, el corpus AmericasNLP tiene 3883 oraciones de entrenamiento, 883 de desarrollo y 1003 de prueba, sin audio y con varias ortografías mezcladas.

**53. ⚠ ¿Cuántos hablantes de asháninka hay? ¿A cuántos beneficiaría?** *(Problema)*
La tesis no se apoya en una cifra de población; el beneficiario declarado son las comunidades asháninka en general. Si se pregunta, el dato de referencia es el Censo 2017 del INEI (verificar la cifra exacta antes de citarla). Lo importante es aclarar que la tesis no mide el beneficio en la población: demuestra la viabilidad técnica y deja listo el protocolo para medir la comprensión.

**54. ¿Qué licencias limitan el uso del sistema?** *(Ética y limitaciones)*
La voz MMS y los pesos de BiTAM tienen licencia CC BY-NC (no comercial), así que el servicio solo puede usarse sin fines de lucro y los pesos no se redistribuyen: se descargan y verifican aparte. El aviso de licencia viaja en los metadatos del audio y en el manifiesto.

**55. ¿Por qué TV Perú como fuente?** *(Traducción)*
Es un medio público con noticias de interés nacional y un canal RSS o portada que se pueden leer automáticamente. Cada nota importada registra como procedencia la URL original. La licencia de reutilización de sus contenidos está pendiente de confirmar y figura como limitación.

**56. ¿Por qué eSpeak NG como línea base?** *(Validación técnica)*
Es un sintetizador por reglas, abierto y disponible, que puede leer los fonemas del asháninka con voz castellana. Representa la alternativa que existía sin un modelo neuronal para la lengua. Lo integramos detrás de la misma interfaz de motor, así que la comparación usa la misma cadena de texto.

**57. ¿Qué contrastes van a probar?** *(Experimento)*
Tres, fijados antes de recoger datos: la voz frente al texto (C2 − C1), el resaltado sumado a la voz (C3 − C2) y el avatar sumado a voz y texto (C4 − C3). Cada uno bilateral con corrección de Holm. Esperamos que sean positivos, pero la teoría multimedia admite un efecto negativo por redundancia.

**58. ¿Qué es un cuadrado latino de Williams y por qué lo usan?** *(Experimento)*
Es un diseño que ordena las condiciones de modo que cada una aparece una vez en cada posición y cada condición precede a cada otra el mismo número de veces. Así se contrabalancea el orden y también los efectos de arrastre de una condición sobre la siguiente.

**59. ¿Cómo será la evaluación perceptiva de la voz?** *(Experimento)*
Hablantes nativos adultos, con consentimiento informado, escuchan en orden aleatorio y sin saber el motor oraciones de prueba sintetizadas con MMS y con eSpeak NG; escriben lo que entienden y puntúan la naturalidad de 1 a 5 (MOS). El 10 % de los audios se repite para medir la fiabilidad del oyente. Se reporta la diferencia pareada MMS − eSpeak NG con IC 95 % por bootstrap y el alfa de Krippendorff para el MOS.

**60. ¿Qué dice la literatura sobre si combinar canales ayuda o perjudica?** *(Estado del arte)*
La teoría cognitiva del aprendizaje multimedia (Mayer y Fiorella, 2022) predice que combinar canal verbal y visual favorece la comprensión, pero advierte que la información redundante, como narración y texto idéntico, puede sobrecargar al receptor. Li et al. (2025) muestran que la forma de combinar los medios modula la carga cognitiva. Por eso nuestros contrastes pueden salir positivos o negativos, y lo dejamos explícito.

**61. ¿En qué se diferencian de los presentadores de noticias con IA, como Alice en Zimbabue?** *(Estado del arte)*
Esos presentadores narran en lenguas mayoritarias y se estudian por su atractivo, credibilidad o aceptación (Xue et al., 2022; Chen et al., 2025; Ndlovu, 2024), no por la comprensión. Nosotros usamos la lengua materna de la audiencia, avisamos que la voz y el avatar son sintéticos y diseñamos el experimento para medir directamente la comprensión.

**62. ¿Por qué un monolito y no microservicios?** *(Arquitectura)*
Porque la escala es pequeña y las mediciones lo justificaron: un monolito modular con hilos (máximo 8 síntesis) se despliega en un nodo y no necesita administración de colas. Solo separamos el traductor, por incompatibilidad de dependencias. La especificación inicial preveía Celery/Redis, PostgreSQL y un servidor con GPU, y las mediciones nos llevaron a simplificar.

**63. ¿Cómo aseguraron la calidad del software?** *(Arquitectura)*
Con 595 pruebas automáticas: 464 del servidor (más 3 omitidas por diseño), 95 del cliente y 36 de extremo a extremo en Chromium real, incluida una auditoría de accesibilidad con axe-core (0 violaciones críticas o graves). Un gancho de pre-commit ejecuta el análisis estático y las pruebas rápidas, y un script ejecuta todo en un comando.

**64. ¿Cómo protegen el servicio si la API es pública?** *(Arquitectura)*
Con cabeceras de seguridad y política de contenido (CSP), un límite de peticiones por IP y, en producción, una lista blanca que deja abiertas solo las rutas de lectura y el envío de eventos; todo lo demás responde 404. La gestión se hace por la línea de comandos del servidor, por SSH. Estos middlewares son ASGI puros para no romper el streaming NDJSON ni las respuestas 206.

**65. ¿Cómo lo despliegan?** *(Arquitectura)*
Con Docker Compose: una imagen de varias etapas, que compila la PWA y luego contiene Python, eSpeak NG y FFmpeg, ejecutada con un usuario sin privilegios, y el proxy Caddy, que es el único que publica puertos. Los pesos del modelo no van en la imagen: un servicio de una sola vez los descarga y verifica contra su SHA-256. Se verificó en un despliegue local en amd64.

**66. ¿Qué los motivó, qué avances lo hicieron posible ahora?** *(Problema)*
Tres avances recientes: MMS publicó un modelo de voz para el asháninka (Pratap et al., 2024); NLLB-200 y la adaptación con LoRA permiten traductores con pocos datos; y hay evidencia de que rostros sintéticos y materiales audiovisuales en lenguas originarias mejoran la comprensión.

**67. ¿Qué evidencia hay de que la falta de información en la lengua propia es un problema real en el Perú?** *(Problema)*
Valdivia-Gago et al. (2026) estudiaron la comunicación sanitaria con pueblos indígenas en Loreto y Junín durante la COVID-19, y documentaron barreras lingüísticas, videos poco claros y demoras en contratar radios locales. En Junín habitan comunidades asháninka.

**68. ¿Qué pasa con las oraciones que no se pueden pronunciar bien?** *(Lengua y ortografía)*
Una validación estricta bloquea para la voz toda oración con caracteres fuera del vocabulario del modelo: esa oración se entrega solo como texto. Nunca se sintetiza algo que sabemos que saldría mal.

**69. ¿Cómo tratan los números, fechas y siglas?** *(Lengua y ortografía)*
Con tablas declarativas que esperan la validación de un lingüista. Mientras tanto, se leen en castellano o quedan sin resolver, sin que ningún token se descarte. El texto original se sigue resaltando mientras suena su forma expandida.

**70. ¿Qué brechas cierra la tesis?** *(Estado del arte)*
La 1 queda cerrada a nivel técnico (cadena completa en CPU, 595 pruebas sin fallos). La 3 queda cerrada en simulación (reproducción completa sin red, 194 KB por minuto), falta un teléfono real. La 2 queda abierta hasta el trabajo de campo: tenemos el protocolo e instrumentos verificados.

---

## Nivel 4 · Menos probables (preguntas 71–100)

Detalles técnicos finos; suelen salir solo si un jurado especialista profundiza.

**71. ¿Cómo lo van a analizar?** *(Experimento)*
Con un modelo lineal mixto de la proporción de aciertos, con condición, posición, noticia y alfabetización como efectos fijos y un intercepto aleatorio por participante. Como secundarios: Friedman y Wilcoxon con tamaño de efecto, bootstrap sobre participantes y dos análisis de sensibilidad (sin los bloques con el avatar degradado y con la proporción de segmentos bloqueados como covariable). El piloto no entra en el análisis confirmatorio.

**72. ¿Qué miden además de la comprensión?** *(Experimento)*
Tras cada noticia: cuatro ítems de comprensión de opción múltiple en modalidad oral, la escala de esfuerzo mental de Paas (1–9) y tres ítems de aceptabilidad (1–5). La aplicación registra tiempos, repeticiones, pausas y degradación del avatar. Al final: variante, edad, alfabetización y familiaridad con la tecnología, sin datos personales. El esfuerzo mental permite distinguir la sobrecarga de la irrelevancia.

**73. ¿En qué equipos midieron?** *(Validación técnica)*
En CPU, sin GPU, en un AMD Ryzen 7 5700X (16 hilos, 24 GB, Windows 11) y en un Intel de 12 hilos para repetir mediciones. El traductor corrió en una GPU GTX 1060. El cliente se midió en Chromium con y sin un perfil móvil simulado: CPU cuatro veces más lenta y red 4G de 9 Mbps con 150 ms de latencia.

**74. ⚠ ¿Por qué el desfase al arrancar (55 ms) supera un cuadro de animación si la propiedad P1 dice que está acotado?** *(Validación técnica)*
Porque P1 solo acota el error de dibujo. El desfase total suma además el error del reloj del audio en el navegador, que al arrancar es mayor (36,6 ms) y que P1 no cubre. El filtro de máximo lo reduce a menos de 7,5 ms en régimen. Aun así, ambos valores cumplen la meta de 80 ms.

**75. ⚠ Frente al alineador CTC el error fue de 63,9 ms de media. ¿No es mucho?** *(Aporte)*
Esa diferencia refleja dos definiciones distintas de los límites: el CTC marca intervalos interiores a cada sonido, mientras que nuestras duraciones cubren todo el audio. La mediana fue de 34 ms y el 74 % de las palabras quedó por debajo de 80 ms; unas pocas palabras concentran las discrepancias. Lo que garantiza la sincronía es que las duraciones reproducen el audio trama a trama.

**76. ¿Cómo pasan de las duraciones al texto resaltado?** *(Aporte)*
El inicio de cada carácter es la suma de las duraciones anteriores. Con mapas de alineación entre el texto original, el canónico y el del sintetizador, cada fragmento del texto original recibe el intervalo de los caracteres que produjo. Por eso "MINSA" o "2026" se resaltan mientras suena su forma expandida. Cada palabra hereda el inicio de su primer grafema y el fin del último.

**77. ¿Qué es un visema y cómo generan los del avatar?** *(Aporte)*
Un visema es la forma visible de la boca asociada a uno o varios fonemas. Cada grafema se asigna a pesos sobre seis canales de boca (A, E, I, O, U y cierre labial). Una consonante sin forma labial adopta el 35 % de la vocal siguiente para imitar la coarticulación, y entre eventos se inserta una transición lineal de hasta 50 ms. El mapa es provisional y está marcado como pendiente de validación.

**78. ¿Qué hace el teléfono? ¿Ejecuta algún modelo?** *(Aporte)*
No ejecuta ningún modelo. El servidor calcula la línea de tiempo una sola vez; el teléfono solo interpola el fotograma clave vigente, localizado por búsqueda binaria, con un costo prácticamente constante por cuadro.

**79. ¿Cómo sincronizan con el audio si el navegador reporta el tiempo con saltos?** *(Aporte)*
El tiempo del audio es el reloj maestro, pero el navegador lo actualiza a saltos y con retraso. Estimamos el desfase con un filtro de máximo sobre las últimas 24 observaciones de la posición del audio y del reloj monotónico, y en cada cuadro interpolamos con ese reloj corregido. En régimen, el error del reloj queda por debajo de 7,5 ms.

**80. ¿Cuál es el costo computacional del enfoque?** *(Aporte)*
En el servidor, el procesamiento propio es lineal en el número de caracteres; la inferencia de la voz domina por más de dos órdenes de magnitud (0,78 ms por oración del canal de texto frente a unos 190 ms de síntesis por segundo de audio). En el cliente, cada cuadro cuesta O(log K + C), con K fotogramas clave y C = 6 canales.

**81. ¿Qué propiedades garantiza el diseño?** *(Aporte)*
Tres: P1, un error de dibujo de la boca acotado por un cuadro de animación (≤ 33 ms a 30 fps); P2, un consumo de datos cerca de 97 % menor que un video de 480p; y P3, la reproducción en teléfonos sin GPU dedicada, con paso a imagen fija.

**82. ¿El enfoque sirve para otras lenguas?** *(Aporte)*
Sí, para cualquier lengua con un modelo de voz que exponga sus duraciones, como los más de mil modelos de MMS. Cambian las reglas de normalización, el adaptador y el mapa de visemas, que son archivos declarativos.

**83. ¿Por qué no generan los tiempos con un alineador forzado, como se hace normalmente?** *(Aporte)*
Porque el propio modelo ya los conoce: reutilizarlos evita un paso de inferencia y garantiza que corresponden exactamente al audio. Usamos el alineador CTC de MMS solo como referencia para contrastar.

**84. ¿Qué variante del asháninka cubre el sistema?** *(Lengua y ortografía)*
La del corpus AmericasNLP, que mezcla variantes y no las representa por igual. Es una amenaza a la validez externa que reconocemos; por eso el protocolo pide a cada participante declarar su variante y el análisis la desglosa.

**85. ¿Qué es la conversión grafema-fonema en su sistema?** *(Lengua y ortografía)*
Cada palabra se segmenta en grafemas de un inventario de 20 del corpus, eligiendo en cada posición el más largo que coincide, de modo que ⟨ch⟩, ⟨sh⟩, ⟨ts⟩ y ⟨ty⟩ forman una unidad. Esos grafemas alimentan los visemas y la alineación.

**86. ¿Qué problema tenía el tokenizador del modelo?** *(Lengua y ortografía)*
VITS intercala un símbolo blanco entre caracteres, y en este modelo el blanco coincide con la letra "a". El tokenizador de referencia de Hugging Face rompe la entrada en 48 de 100 oraciones, así que construimos la secuencia de entrada directamente. Eso bajó el CER de 0,059 a 0,055 (diferencia pareada −0,0034; p = 0,046).

**87. ¿Por qué reglas declarativas y no transductores de estados finitos?** *(Lengua y ortografía)*
Porque un lingüista o hablante puede leerlas y corregirlas en un archivo YAML sin programar ni reentrenar nada, y cada regla lleva su estado de validación. Los transductores compilados (Manohar et al., 2022) son más difíciles de auditar.

**88. ¿Qué ortografía usa el texto que ve el usuario?** *(Lengua y ortografía)*
La ortografía mayoritaria del corpus AmericasNLP (k, b, ts, ñ). El adaptador solo afecta al texto que se envía al sintetizador; el usuario ve el texto canónico.

**89. ¿Cómo eligieron la variante del adaptador?** *(Lengua y ortografía)*
Con una regla fijada de antemano sobre una prueba de ida y vuelta en 100 oraciones de la partición de desarrollo: sintetizar, transcribir con el reconocedor de MMS y medir el CER. Nunca usamos la partición de prueba para elegir.

**90. ¿Qué es chrF++ y por qué lo usaron?** *(Traducción)*
Es una medida F sobre n-gramas de caracteres y de palabras entre la traducción y la referencia. AmericasNLP la adoptó porque tolera la rica morfología de estas lenguas, donde una palabra larga lleva muchos morfemas y una medida por palabras completas sería demasiado severa.

**91. ¿Por qué BiTAM corre como un servicio aparte?** *(Traducción)*
Porque sus dependencias (torch 2.6, transformers 4.57, peft 0.17) son incompatibles con las del servidor (transformers 5). Separarlo evita conflictos y permite ejecutarlo en otra máquina con GPU.

**92. ¿Qué son los lotes de cuatro y qué ganaron?** *(Traducción)*
Enviar las oraciones al traductor de cuatro en cuatro. Redujo el tiempo de traducción de tres notas reales de TV Perú de 978 s a 494 s (−50 %), con una variación de chrF++ de 0,07 puntos, despreciable.

**93. ¿Qué pasa si el traductor no responde?** *(Traducción)*
La nota queda pendiente y nunca se publica en castellano; tras tres fallos se descarta. Además, cada nota se recorta a 12 oraciones y 2500 caracteres, porque las oraciones cortas reducen errores de traducción y se escuchan como unidades de sentido.

**94. ¿Por qué SQLite y no PostgreSQL?** *(Arquitectura)*
Porque no requiere administración y basta para un solo escritor. Usamos el modo WAL y una transacción por segmento, lo que resolvió un bloqueo con varios streams simultáneos. Si el servicio creciera, el cambio de base de datos sería localizado gracias a SQLModel.

**95. ¿Por qué Preact y no React?** *(Arquitectura)*
Por el presupuesto de carga inicial (menos de 3 MB): Preact es mucho más ligero. Las bibliotecas del avatar (three.js, three-vrm) se cargan con import() diferido, solo en la condición C4.

**96. ¿Cómo se empaqueta el audio y por qué Opus?** *(Arquitectura)*
Cada oración se codifica en Opus a 24 kbps (medido a 25,8 kbps, unos 194 KB por minuto) y en MP3 de respaldo. Opus da buena calidad de voz a muy baja tasa de bits. Cada archivo se nombra con el hash de todo lo que lo determina (texto, motor, revisión, adaptador, parámetros, tasa de bits), así que el mismo contenido nunca se sintetiza ni se descarga dos veces.

**97. ¿Cómo garantizan que el mismo texto produce siempre el mismo audio?** *(Arquitectura)*
La semilla de cada oración se deriva del SHA-256 del texto, el motor, la revisión y el adaptador. El modelo de voz se fija por revisión y SHA-256, y las versiones de las bibliotecas en archivos de bloqueo.

**98. ¿Qué tecnologías usaron?** *(Arquitectura)*
Servidor: Python 3.11, FastAPI, SQLModel sobre SQLite, PyTorch y Transformers, eSpeak NG y FFmpeg. Traductor: PyTorch, Transformers y PEFT. Cliente: TypeScript, Preact, Vite, three.js, three-vrm, IndexedDB y un service worker propio. Pruebas: pytest, Vitest, Playwright, axe-core y Ruff. Despliegue: Docker, Docker Compose y Caddy.

**99. ¿Qué antecedente es el más cercano en comprensión?** *(Estado del arte)*
Shan et al. (2022): un rostro generado por una red neuronal mejoró la comprensión del habla en ruido frente a una imagen fija, sin llegar al video real. Y Mamani-Cori et al. (2026): materiales en quechua en audio y video mejoraron el conocimiento de escolares. Ninguno usa voz sintética ni una lengua amazónica.

**100. ¿Qué aportan los antecedentes éticos?** *(Estado del arte)*
Perera et al. (2025) advierten que la IA puede erosionar los conocimientos indígenas y apropiarse de sus datos; los principios CARE (Carroll et al., 2021) piden beneficio colectivo y control de la comunidad; Tiwari et al. (2026) piden gobernanza antes de desplegar voces sintéticas. Son sobre todo conceptuales; el PVNA los lleva a la práctica con avisos, anonimización y reglas marcadas como no validadas.

---

## Consejos para responder

- **Si no saben algo, díganlo.** "Eso no lo medimos; lo que sí medimos es…" es mejor que improvisar una cifra.
- **Distingan siempre lo medido de lo calculado o simulado:** el video de 480p es un cálculo; el móvil es un perfil simulado; el experimento está verificado con datos simulados, no aplicado.
- **Ante críticas sobre lo que falta** (hablantes, Android real, validación lingüística), respondan con la frase de la tesis: la tesis establece la viabilidad técnica y deja el protocolo listo; el efecto sobre la comprensión se establecerá con la comunidad.
- **Tengan a mano las cifras clave:** 26 ms de desfase (meta 80), 31,9 KB de carga inicial (meta 3 MB), 44 ms de TTFA (meta 2 s), CER 0,052 frente a 0,229 (−77 %), 52,95 % → 3,77 % de palabras con caracteres perdidos, 595 pruebas, 64 participantes, chrF++ 26,39.
