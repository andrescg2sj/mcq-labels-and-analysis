

#IMAGE_OUTPUT = "browser"

PLOT_PARAMS = {
    "image_output": "browser"
}

AXES_TITLE_SIZE = 32
BAR_LABEL_SIZE=28



class DetailLog:

    instance = None

    def __new__(cls):
        if cls.instance is None:
            cls.instance = super().__new__(cls)
        return cls.instance
    
    

    def __init__(self, level=0):
        self.level = level
    

    @staticmethod
    def get_instance():
        return DetailLog()


    def print(self, level, *args):
        if level >= self.level:
            print(*args)


