
def Round_nums(follows):
    follows_str = str(follows)
    
    if len(follows_str) < 4:
        return str(follows)
    elif len(follows_str) < 7:
        thousands = follows / 1000.0
        return f"{round(thousands, 1)}K"
    elif len(follows_str) < 10:
        millions = follows / 1000000.0
        return f"{round(millions, 1)}M"
    else:
        billions = follows / 1000000000.0
        return f"{round(billions, 1)}B"

