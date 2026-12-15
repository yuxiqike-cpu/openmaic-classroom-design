# 示例：三年级《线和角》改错课（29 页）。运行后在本目录生成 course.json 和 scenes_src/
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from correction_lib import write_course
import lesson1, lesson2, lesson3
write_course(os.path.join(HERE, 'out'), '线和角改错课', 27, '三年级《线和角》改错课：逐题改作业里的错题，每个知识点改错后做一道新题，最后 5 关闯关用到生活里。', lesson1.PAGES + lesson2.PAGES + lesson3.PAGES)
