# Guion de exposición: PVNA (10–12 min, dos expositores)

Ritmo de referencia: unas 130 palabras por minuto, hablando con calma (1426 palabras ≈ 11 min en total). Los tiempos entre corchetes son orientativos.

---

## EXPOSITOR 1: diapositivas 1 a 5 (≈ 5 min 45 s)

### Diapositiva 1: Portada [0:30]

Buenos días, señores miembros del jurado y compañeros. Mi nombre es [Expositor 1] y, junto con [Expositor 2], presentamos nuestra tesis: «Servicio web de noticias en lengua asháninka para mejorar el acceso a la información mediante síntesis de voz, texto y avatar», asesorada por el doctor David Mauricio.

En pocas palabras, construimos un presentador virtual, el PVNA, que lleva noticias en asháninka al teléfono por tres canales: una voz sintética, el texto que se resalta mientras se escucha y un avatar que mueve la boca al ritmo de la voz.

### Diapositiva 2: Problema [1:30]

Empecemos por el problema. El asháninka es una lengua amazónica de tradición oral, y las comunidades que la hablan tienen conectividad intermitente. Estudios recientes con comunidades indígenas, como el de Harris y colegas, de 2025, muestran que la información llega mejor cuando se ofrece en la lengua propia y por canales orales. Sin embargo, las noticias casi no llegan en asháninka.

La tecnología para cambiar esto existe, pero por separado y pensada para otras lenguas. La traducción automática hacia lenguas indígenas de América sigue limitada por la escasez de datos paralelos, como reportan Kann y colegas. Y los avatares que hablan, los llamados métodos de cabeza parlante, se entrenan en inglés y chino, generan video y requieren GPU.

De la revisión de la literatura identificamos tres brechas: no existe una arquitectura completa para una lengua amazónica de bajos recursos; no hay evidencia de que combinar voz, texto y avatar mejore la comprensión; y no hay una forma de entregar contenido multimedia con conectividad limitada.

Esto nos lleva a nuestra pregunta: ¿cómo presentar noticias en asháninka con voz, texto y avatar sincronizados, en un teléfono con conectividad limitada y sin GPU, y cómo evaluar con sus hablantes el aporte de cada canal?

### Diapositiva 3: Objetivos [1:00]

Para responderla, planteamos como objetivo general desarrollar y validar técnicamente el PVNA, sincronizando sus tres canales con una línea de tiempo derivada del propio sintetizador de voz, sin GPU y con conectividad limitada, y dejar verificado el protocolo para evaluarlo con hablantes nativos.

Este objetivo se descompone en cinco objetivos específicos, cada uno con su capítulo: revisar la literatura e identificar las brechas; diseñar la arquitectura y la línea de tiempo; implementar el servidor, el traductor y la aplicación; validar técnicamente con metas fijadas antes de medir; y diseñar y verificar el protocolo con hablantes. Este último aparece en otro color porque su aplicación depende de la aprobación del comité de ética.

### Diapositiva 4: Arquitectura [1:15]

Esta es la arquitectura, con nueve componentes organizados en tres bloques.

Primero, un servidor que trabaja por lotes: adquiere noticias de TV Perú, las traduce al asháninka con BiTAM, un traductor basado en NLLB-200, normaliza la ortografía, sintetiza la voz con el modelo MMS y empaqueta cada noticia una sola vez. Así, el teléfono no espera a que se genere la voz: descarga archivos ya listos.

Segundo, en el centro, la línea de tiempo: las duraciones que calcula el sintetizador gobiernan la boca del avatar y el resaltado del texto con un mismo reloj.

Y tercero, el cliente: una aplicación web progresiva que guarda las noticias mientras hay señal y las reproduce después sin conexión, en cuatro condiciones: C1, solo texto; C2, voz; C3, voz con texto resaltado; y C4, con avatar.

### Diapositiva 5: Aporte [1:30]

Aquí está nuestro aporte principal. El sintetizador que usamos, VITS, predice cuánto dura cada símbolo antes de generar el audio, y comprobamos que la suma de esas duraciones reproduce el audio trama a trama. Entonces, en lugar de descartarlas, las convertimos en una línea de tiempo: primero en tiempos por carácter y por palabra, alineados con el texto original; luego en visemas, es decir, posiciones de la boca, y en los fragmentos de texto que se resaltan. El servidor calcula esto una sola vez y el teléfono solo interpola.

La tabla muestra la diferencia con los métodos de cabeza parlante. Ellos infieren la boca a partir del audio con una red neuronal; nosotros la tomamos de las duraciones del sintetizador. Ellos entregan video; nosotros, audio Opus, texto y una pista JSON. Ellos necesitan GPU; nosotros, CPU en el servidor y una interpolación en el teléfono. Y sin conexión, en lugar de descargar un video, la noticia se reproduce completa desde la caché.

Un segundo aporte es un adaptador ortográfico: el modelo de voz MMS fue entrenado con otra ortografía y descartaba en silencio letras como la k, la b y la ñ; el adaptador permite usarlo sin reentrenarlo.

Con esto le paso la palabra a mi compañero, que presentará el artefacto y su validación.

---

## EXPOSITOR 2: diapositivas 6 a 10 (≈ 5 min 30 s)

### Diapositiva 6: Artefacto [1:00]

Gracias. El artefacto está implementado y en funcionamiento. En la figura se ve en un teléfono: a la izquierda, la lista de noticias; al centro, la condición C3, con voz y texto resaltado; y a la derecha, la condición C4, con el avatar.

El servidor está hecho en Python con FastAPI y SQLite, y ejecuta el modelo de voz en CPU. El traductor BiTAM corre como un servicio aparte, porque sus dependencias son incompatibles con las del servidor. El cliente es una PWA en Preact, con three.js para el avatar y un service worker propio para el modo sin conexión. Todo se despliega con Docker Compose y Caddy, en contenedores sin privilegios. Para asegurar la calidad, el sistema cuenta con 595 pruebas automáticas de servidor, cliente y extremo a extremo, todas sin fallos.

### Diapositiva 7: Validación técnica [1:30]

Pasemos a la validación técnica. Un punto de método importante: definimos las métricas y sus metas antes de medir, para no ajustarlas a los resultados.

El desfase entre la boca del avatar y el sonido fue de 26 milisegundos, frente a una meta de 80. La carga inicial de la interfaz pesa 31,9 kilobytes, muy por debajo del límite de 3 megabytes. El primer audio llega en 44 milisegundos en el percentil 95, gracias al modo por lotes, cuando la meta era menos de 2 segundos. Y en los 9 casos de prueba la noticia se reprodujo completa sin conexión.

En sincronía, las duraciones reprodujeron el audio en las 50 oraciones probadas, y en 40 clips la boca se adelanta apenas 10,8 milisegundos. Sobre el alcance, somos transparentes: medimos en escritorio y en un perfil móvil simulado, con una CPU cuatro veces más lenta y red 4G; falta medir en un teléfono Android de gama media real.

### Diapositiva 8: Líneas base [1:30]

También comparamos con líneas base. El gráfico muestra el error de caracteres de la voz en 200 oraciones de prueba: con eSpeak NG, una voz castellana, fue de 0,229; con nuestra voz, MMS con el adaptador, bajó a 0,052, es decir, 77 % menos.

En la tabla: sin el adaptador, el 52,95 % de las palabras tenía letras que el modelo descartaba en silencio; con el adaptador, solo el 3,77 %. Con ocho clientes simultáneos, el primer audio tarda 8559 milisegundos si se sintetiza en vivo, y 66 en nuestro modo por lotes: 130 veces menos. Un minuto de noticia en audio ocupa unos 194 kilobytes, frente a unos 7,5 megabytes de un video en 480p; este último dato es un cálculo, no una medición. Y traducir en lotes de cuatro redujo a la mitad el tiempo de traducción de tres notas de TV Perú.

El hallazgo principal es que el adaptador ortográfico pesó más que el modelo de voz. Una aclaración: el error de caracteres mide consistencia, no inteligibilidad; la inteligibilidad solo se puede medir con oyentes.

### Diapositiva 9: Conclusiones y trabajos futuros [1:15]

Concluimos que es técnicamente viable llevar noticias habladas, escritas y visuales en asháninka a un teléfono sin GPU; que la línea de tiempo del sintetizador sincroniza voz, texto y avatar sin generar video; y que el sistema cumple sus metas en escritorio, en perfil móvil simulado y en modo por lotes.

Para la evaluación con hablantes dejamos listos los protocolos de escucha y de comprensión, y diseñamos un experimento intra-sujeto con las cuatro condiciones, ordenadas con un cuadrado latino de Williams de 4 por 4, para 64 participantes. Lo verificamos con datos simulados: el intervalo de confianza al 95 % cubrió el efecto entre el 94,5 y el 95,5 % de 200 réplicas, como se espera de un análisis bien calibrado.

Como trabajos futuros: aplicar esta evaluación tras la aprobación del comité de ética; medir en un Android de gama media y desplegar en la nube; y validar los recursos lingüísticos y diseñar la voz y el avatar junto con la comunidad. Lo que queda por establecer, con los propios hablantes, es si la presentación multimodal mejora la comprensión.

### Diapositiva 10: Referencias [0:15]

Estas son las referencias principales citadas en la exposición; la lista completa, de 58 referencias, está en la tesis. Muchas gracias por su atención; quedamos atentos a sus preguntas.
