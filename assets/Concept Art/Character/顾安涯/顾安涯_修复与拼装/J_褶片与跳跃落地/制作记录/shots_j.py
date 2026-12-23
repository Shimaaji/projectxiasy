"""Windows and azimuths for the multi-camera proofs. Hold enough frames on either side of a contact."""
WINDOWS={'hop':(16,67),'leap':(19,68),'side':(17,67),'sit':(27,108),'repeat':(16,110)}
# First and last frames, hair camera azimuth, skirt azimuth.
ANGLES={'hop':(-141.,-53.),'leap':(132.,67.),'side':(-128.,-50.),'sit':(155.,55.),'repeat':(-134.,59.)}
COMPARE={'run':(1,20),'hop':(22,57),'side':(31,61),'leap':(26,61),'sit':(29,94),'repeat':(34,96)}
PANEL={'hop':[(17,'收臂'),(34,'腾空'),(47,'屈膝'),(51,'回摆')],
       'leap':[(31,'蹬离'),(39,'提膝'),(46,'左脚先接地'),(52,'缓冲'),(57,'发尾回落')],
       'side':[(34,'侧向腾空'),(40,'右脚触地'),(42,'左脚落下'),(52,'外发掠过袖口')],
       'sit':[(30,'下压'),(47,'最低点'),(75,'重心左移'),(83,'重新蓄力'),(96,'回升')],
       'repeat':[(29,'小跳'),(38,'借力'),(50,'高跳'),(57,'双脚接地'),(68,'蹲停'),(89,'压低')]}
