# Agent initialization file
from .CoordinatorAgent import CoordinatorAgent
from .CourseraAgent import CourseraAgent
from .UdemyAgent import UdemyAgent
from .UdacityAgent import UdacityAgent
from .OnlineTeacherAgent import OnlineTeacherAgent

__all__ = [
    'CoordinatorAgent',
    'CourseraAgent',
    'UdemyAgent',
    'UdacityAgent',
    'OnlineTeacherAgent'
]
