# Referencias del artículo (v10) reescritas en estilo IEEE, como pide Formato.docx. Solo cambia la forma: los
# autores, títulos, revistas, volúmenes, páginas, años y DOI son exactamente los del v10. Donde el v10 da solo la
# página inicial o el número de artículo, se conserva así («p.» o «Art. no.»). *texto* = cursiva.
# Clave: número del corpus de revisión (int) o nombre de la referencia técnica complementaria (str).
REFS = {
    1: "T. Saeki, S. Maiti, X. Li, S. Watanabe, S. Takamichi, and H. Saruwatari, “Text-inductive graphone-based "
       "language adaptation for low-resource speech synthesis,” *IEEE/ACM Transactions on Audio, Speech, and "
       "Language Processing*, vol. 32, p. 1829, 2024.",
    2: "C. Gong, X. Wang, E. Cooper, D. Wells, L. Wang, J. Dang, K. Richmond, and J. Yamagishi, “ZMM-TTS: Zero-shot "
       "multilingual and multispeaker speech synthesis conditioned on self-supervised discrete speech "
       "representations,” *IEEE/ACM Transactions on Audio, Speech, and Language Processing*, vol. 32, p. 4036, 2024.",
    3: "M. H. Alshahrani and M. S. Maashi, “A systematic literature review: Facial expression and lip movement "
       "synchronization of an audio track,” *IEEE Access*, 2024, doi: 10.1109/ACCESS.2024.3404056.",
    4: "K. Xue, Y. Li, and H. Jin, “What do you think of AI? Research on the influence of AI news anchor image on "
       "watching intention,” *Behavioral Sciences*, vol. 12, Art. no. 465, 2022, doi: 10.3390/bs12110465.",
    5: "R. Harris, F. Kolahdooz, A. Omidimorad et al., “Communication access, public health information sources, and "
       "language preference during the COVID-19 pandemic in Indigenous communities in Northwest Territories, "
       "Canada,” *PLOS ONE*, 2025, doi: 10.1371/journal.pone.0330394.",
    6: "T. Shan, C. E. Wenner, C. Xu, Z. Duan, and R. K. Maddox, “Speech-in-noise comprehension is improved when "
       "viewing a deep-neural-network-generated talking face,” *Trends in Hearing*, vol. 26, 2022, "
       "doi: 10.1177/23312165221136934.",
    7: "A. Valdivia-Gago, P. J. García, S. L. Harper, A. Soria, and C. Zavaleta-Cortijo, “‘What's the point, when "
       "we're already dead?’ Implementation challenges of COVID-19 public policies for indigenous peoples in the "
       "Peruvian Amazon,” *PLOS ONE*, vol. 21, no. 1, Art. no. e0340774, 2026.",
    8: "V. Mamani-Cori et al., “Comparative effectiveness of culturally adapted oral health education in rural "
       "Quechua-speaking schoolchildren: A cluster quasi-experimental study,” *Frontiers in Oral Health*, vol. 7, "
       "Art. no. 1903080, 2026.",
    9: "D. Jiang, J. Chang, L. You, S. Bian, R. Kosk, and G. Maguire, “Audio-driven facial animation with deep "
       "learning: A survey,” *Information*, vol. 15, Art. no. 675, 2024.",
    10: "Y. Ma, L. Wang, X. Lan, and Y. Xiao, “Neural mechanisms of video learning influenced by pedagogical agents' "
        "image and voice: An fNIRS study,” *Frontiers in Psychology*, vol. 17, Art. no. 1863163, 2026.",
    11: "J. Chen, Y. Zeng, and X. Qiu, “Digital anchors vs. human anchors: A study of the effects of credibility "
        "endorsement and psychological distance on policy adoption intention,” *Frontiers in Psychology*, 2025, "
        "doi: 10.3389/fpsyg.2025.1650691.",
    12: "C. Gong, “AI voices reduce cognitive activity? A psychophysiological study of the media effect of AI and "
        "human newscasts in Chinese journalism,” *Frontiers in Psychology*, 2023, doi: 10.3389/fpsyg.2023.1243078.",
    13: "S. Bhushan, V. P. Mishra, V. Rishiwal, S. Arunkumar, and U. Agarwal, “Advancing text-to-speech systems for "
        "low-resource languages: Challenges, innovations, and future directions,” *IEEE Access*, 2025, "
        "doi: 10.1109/ACCESS.2025.3605236.",
    14: "M. Meng, Y. Zhao, B. Zhang, Y. Zhu, W. Shi, M. Wen, and Z. Fan, “A survey of talking head synthesis "
        "techniques: Portrait generation, driving mechanisms, and editing,” *ACM Computing Surveys*, vol. 58, "
        "no. 7, Art. no. 188, 2026.",
    15: "A. Pine, E. Cooper, D. Guzmán et al., “Speech generation for Indigenous language education,” *Computer "
        "Speech & Language*, vol. 90, Art. no. 101723, 2025.",
    16: "V. K. Rakesh, S. Mazumdar, A. Das, T. Samanta, R. P. Maity, and S. Pal, “Advancements in talking head "
        "generation: A comprehensive review of techniques, metrics, and challenges,” *The Visual Computer*, "
        "vol. 42, Art. no. 9, 2026.",
    17: "K. Kann, A. Ebrahimi, M. Mager et al., “AmericasNLI: Machine translation and natural language inference "
        "systems for Indigenous languages of the Americas,” *Frontiers in Artificial Intelligence*, vol. 5, "
        "Art. no. 995667, 2022.",
    18: "M. Ndlovu, “Audience perceptions of AI-driven news presenters: A case of ‘Alice’ in Zimbabwe,” *Media, "
        "Culture & Society*, vol. 46, no. 8, pp. 1692–1706, 2024.",
    19: "H. Temiz, B. Gökberk, and L. Akarun, “TurTalker: Efficient speech-driven 3D talking face for Turkish via "
        "rectified flow matching,” *IEEE Access*, 2026, doi: 10.1109/ACCESS.2026.3744983.",
    20: "M. Perera, R. Vidanaarachchi, S. Chandrashekeran, M. Kennedy, B. Kennedy, and S. Halgamuge, “Indigenous "
        "peoples and artificial intelligence: A systematic review and future directions,” *Big Data & Society*, "
        "2025, doi: 10.1177/20539517251349170.",
    21: "C. Tran and S. Sakti, “SAM Translator: Self-paced learning and mixture-of-experts for cross-lingual "
        "text-to-speech translation,” *IEEE Access*, 2025, doi: 10.1109/ACCESS.2025.3644647.",
    22: "K. Azizah and W. Jatmiko, “Transfer learning, style control, and speaker reconstruction loss for zero-shot "
        "multilingual multi-speaker text-to-speech on low-resource languages,” *IEEE Access*, 2022, "
        "doi: 10.1109/ACCESS.2022.3141200.",
    23: "N. K. Tiwari, D. Kumar, and A. Ekbal, “Voice cloning: A survey of zero-shot and controllable speech "
        "synthesis,” *IEEE Access*, 2026, doi: 10.1109/ACCESS.2026.3722351.",
    24: "S.-H. Lee, H.-Y. Choi, S.-B. Kim, and S.-W. Lee, “HierSpeech++: Bridging the gap between semantic and "
        "acoustic representation of speech by hierarchical variational inference for zero-shot speech synthesis,” "
        "*IEEE Transactions on Neural Networks and Learning Systems*, vol. 36, no. 10, p. 18422, 2025.",
    25: "C. Tran, C. M. Luong, and S. Sakti, “Zero-shot cross-lingual text-to-speech with style-enhanced "
        "normalization and auditory feedback training mechanism,” *IEEE Transactions on Audio, Speech and Language "
        "Processing*, vol. 33, p. 1479, 2025.",
    26: "A. Amalas, M. Ghogho, M. Chetouani, and R. Oulad Haj Thami, “A multilingual training strategy for "
        "low-resource text-to-speech,” *Cognitive Computation*, vol. 18, Art. no. 53, 2026.",
    28: "T. Răgman, A. B. Stânea, H. Cucu, and A. Stan, “How open is open TTS? A practical evaluation of open "
        "source TTS tools,” *IEEE Access*, 2025, doi: 10.1109/ACCESS.2025.3637322.",
    29: "C. Hong, J. H. Lee, and H. K. Kim, “Leveraging low-rank adaptation for parameter-efficient fine-tuning in "
        "multi-speaker adaptive text-to-speech synthesis,” *IEEE Access*, 2024, doi: 10.1109/ACCESS.2024.3515206.",
    30: "M. Adibian and H. Zeinali, “End-to-end multi-speaker FastSpeech2 with hierarchical decoder,” *IEEE "
        "Access*, 2025, doi: 10.1109/ACCESS.2025.3589120.",
    31: "J. Gao, C. Shu, X. Zheng, Z. Lu, and N. Bao, “MergeTalk: Audio-driven talking head generation from single "
        "image with feature merge,” *IEEE Signal Processing Letters*, vol. 31, p. 1850, 2024.",
    32: "Y. Zhuang, B. Cheng, Y. Cheng et al., “Learn2Talk: 3D talking face learns from 2D talking face,” *IEEE "
        "Transactions on Visualization and Computer Graphics*, vol. 31, no. 9, p. 5829, 2025.",
    33: "B. Ma, Y. Cao, and L. Zhang, “Decoupled two-stage talking head generation via Gaussian-landmark-based "
        "neural radiance fields,” *Computational Visual Media*, vol. 11, no. 4, pp. 799–816, 2025.",
    34: "H. Zhang, Z. Yuan, C. Zheng et al., “GSmoothFace: Generalized smooth talking face generation via fine "
        "grained 3D face guidance,” *IEEE Transactions on Visualization and Computer Graphics*, vol. 31, no. 10, "
        "p. 8231, 2025.",
    35: "Z. Chen, X. Wang, L. Xie, H. Yuan, and H. Pan, “LPIPS-AttnWav2Lip: Generic audio-driven lip "
        "synchronization for talking head generation in the wild,” *Speech Communication*, 2023, "
        "doi: 10.1016/j.specom.2023.103028.",
    36: "Z. Zhou, Q. Feng, and H. Li, “SynGauss: Real-time 3D Gaussian splatting for audio-driven talking head "
        "synthesis,” *IEEE Access*, 2025, doi: 10.1109/ACCESS.2025.3548015.",
    37: "I. Froiz-Míguez, P. Fraga-Lamas, and T. M. Fernández-Caramés, “Design, implementation, and practical "
        "evaluation of a voice recognition based IoT home automation system for low-resource languages and "
        "resource-constrained edge IoT devices: A system for Galician and mobile opportunistic scenarios,” *IEEE "
        "Access*, 2023, doi: 10.1109/ACCESS.2023.3286391.",
    38: "J. Canavilhas, “Inteligencia artificial aplicada al periodismo: traducción automática y recomendación de "
        "contenidos en el proyecto ‘A European Perspective’ (UER),” *Revista Latina de Comunicación Social*, "
        "vol. 80, pp. 1–13, 2022, doi: 10.4185/RLCS-2022-1534.",
    39: "I. Modrón-Lecue and P. Sánchez-García, “Inteligencia artificial aplicada al periodismo de servicio público: "
        "innovación multimodal de RTVE,” *Revista Latina de Comunicación Social*, vol. 84, pp. 1–24, 2026, "
        "doi: 10.4185/rlcs-2026-2564.",
    40: "H. Li, Z. Wang, L. Ding, J. Zhang, and G. Wang, “The facts about the effects of pedagogical agents on "
        "learners' cognitive load: A meta-analysis based on 24 studies,” *Frontiers in Psychology*, 2025, "
        "doi: 10.3389/fpsyg.2025.1635465.",
    41: "Z. Espinosa Zárate, C. Camilli Trujillo, and J. Plaza-de-la-Hoz, “Digitalization in vulnerable "
        "populations: A systematic review in Latin America,” *Social Indicators Research*, vol. 170, "
        "pp. 1183–1207, 2023.",
    42: "A. Marshall, K. Osman, J. Rogers, T. Pham, and H. Babacan, “Connecting in the Gulf: Exploring digital "
        "inclusion for Indigenous families on Mornington Island,” *Information, Communication & Society*, vol. 26, "
        "no. 12, pp. 2376–2397, 2023.",
    43: "U. Pradhan and J. Dey, “Language, artificial education, and future-making in indigenous language "
        "education,” *Learning, Media and Technology*, vol. 50, no. 2, pp. 235–248, 2025.",
    44: "J. E. Lewis, H. Whaanga, and C. Yolgörmez, “Abundant intelligences: Placing AI within Indigenous knowledge "
        "frameworks,” *AI & Society*, vol. 40, pp. 2141–2157, 2025.",
    45: "K. Manohar, A. R. Jayan, and R. Rajan, “Mlphon: A multifunctional grapheme-phoneme conversion tool using "
        "finite state transducers,” *IEEE Access*, 2022, doi: 10.1109/ACCESS.2022.3204403.",
    46: "E. Ramos-Aguilar, J. A. Olvera-López, and I. Olmos-Pineda, “Automatic phonetic segmentation of the Yuhmu "
        "language using Mel scale spectral parameters,” *IEEE Latin America Transactions*, vol. 23, no. 11, "
        "p. 950, 2025.",
    47: "L. T. Nguyen and S. Sakti, “ZeST: A zero-resourced speech-to-speech translation approach for unknown, "
        "unpaired, and untranscribed languages,” *IEEE Access*, 2025, doi: 10.1109/ACCESS.2025.3527012.",
    48: "M. Romero, S. Gómez-Canaval, and I. G. Torre, “Automatic speech recognition advancements for Indigenous "
        "languages of the Americas,” *Applied Sciences*, vol. 14, Art. no. 6497, 2024.",
    49: "SEAMLESS Communication Team, “Joint speech and text machine translation for up to 100 languages,” "
        "*Nature*, 2025, doi: 10.1038/s41586-024-08359-z.",
    50: "NLLB Team, “Scaling neural machine translation to 200 languages,” *Nature*, 2024, "
        "doi: 10.1038/s41586-024-07335-x.",
    # ---------------------------------------------------------------- referencias técnicas complementarias
    # sustituye a Carroll et al. (2020), anterior a 2021; la clave y la cita del texto se conservan
    "carroll": "S. R. Carroll, E. Herczog, M. Hudson, K. Russell, and S. Stall, “Operationalizing the CARE and FAIR "
               "principles for Indigenous data futures,” *Scientific Data*, vol. 8, Art. no. 108, 2021, "
               "doi: 10.1038/s41597-021-00892-0.",
    "fielding_a": "R. Fielding, M. Nottingham, and J. Reschke, “HTTP caching,” IETF, RFC 9111, 2022.",
    "fielding_b": "R. Fielding, M. Nottingham, and J. Reschke, “HTTP semantics,” IETF, RFC 9110, 2022.",
    "fisher": "C. G. Fisher, “Confusions among visually perceived consonants,” *Journal of Speech and Hearing "
              "Research*, vol. 11, no. 4, pp. 796–804, 1968.",
    "graves": "A. Graves, S. Fernández, F. Gomez, and J. Schmidhuber, “Connectionist temporal classification: "
              "Labelling unsegmented sequence data with recurrent neural networks,” in *Proceedings of ICML*, 2006, "
              "pp. 369–376.",
    "houlsby": "N. Houlsby, A. Giurgiu, S. Jastrzebski, B. Morrone, Q. de Laroussilhe, A. Gesmundo, M. Attariyan, and "
               "S. Gelly, “Parameter-efficient transfer learning for NLP,” in *Proceedings of ICML*, 2019, "
               "pp. 2790–2799.",
    "hu": "E. J. Hu, Y. Shen, P. Wallis, Z. Allen-Zhu, Y. Li, S. Wang, L. Wang, and W. Chen, “LoRA: Low-rank "
          "adaptation of large language models,” in *Proceedings of ICLR*, 2022.",
    "itu_1998": "ITU-R, *Relative timing of sound and vision for broadcasting*, Recomendación BT.1359-1, 1998.",
    "kim_2021": "J. Kim, J. Kong, and J. Son, “Conditional variational autoencoder with adversarial learning for "
                "end-to-end text-to-speech,” in *Proceedings of ICML*, 2021.",
    # sustituye a Mayer (2020), anterior a 2021; la clave y la cita del texto se conservan
    "mayer": "R. E. Mayer and L. Fiorella, Eds., *The Cambridge Handbook of Multimedia Learning*, 3.ª ed. "
             "Cambridge University Press, 2022.",
    "mohri": "M. Mohri, “Finite-state transducers in language and speech processing,” *Computational Linguistics*, "
             "vol. 23, no. 2, pp. 269–311, 1997.",
    "popovic": "M. Popović, “chrF: Character n-gram F-score for automatic MT evaluation,” in *Proceedings of the "
               "Tenth Workshop on Statistical Machine Translation*, 2015, pp. 392–395.",
    "pratap": "V. Pratap, A. Tjandra, B. Shi et al., “Scaling speech technology to 1,000+ languages,” *Journal of "
              "Machine Learning Research*, vol. 25, no. 97, pp. 1–52, 2024.",
    "valin": "J.-M. Valin, K. Vos, and T. Terriberry, “Definition of the Opus audio codec,” IETF, RFC 6716, 2012.",
    "vaswani": "A. Vaswani, N. Shazeer, N. Parmar et al., “Attention is all you need,” in *Advances in Neural "
               "Information Processing Systems*, 2017.",
    "w3c": "W3C, “Service Workers,” Working Draft, 2022.",
    "williams": "E. J. Williams, “Experimental designs balanced for the estimation of residual effects of "
                "treatments,” *Australian Journal of Scientific Research, Series A*, vol. 2, no. 2, pp. 149–168, "
                "1949.",
}

# Citas autor-año del texto del v10 → clave. Se reconoce la forma entre paréntesis «(X)», la final de un
# paréntesis con otro contenido «; X)» y, para Fisher, la forma narrativa «Fisher (1968)».
AUTOR_ANIO = [
    ("Pratap et al., 2024", "pratap"), ("Vaswani et al., 2017", "vaswani"), ("Hu et al., 2022", "hu"),
    ("Houlsby et al., 2019", "houlsby"), ("Popović, 2015", "popovic"), ("Mohri, 1997", "mohri"),
    ("Kim et al., 2021", "kim_2021"), ("Valin et al., 2012", "valin"), ("Fielding et al., 2022a", "fielding_a"),
    ("Fielding et al., 2022b", "fielding_b"), ("W3C, 2022", "w3c"), ("ITU-R, 1998", "itu_1998"),
    ("Graves et al., 2006", "graves"), ("Carroll et al., 2020", "carroll"), ("Williams, 1949", "williams"),
    ("Mayer, 2020", "mayer"), ("1968", "fisher"),
]
