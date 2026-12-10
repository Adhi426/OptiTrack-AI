import math

def angular_error(center, width, height, focal):
    """Camera-relative yaw and elevation in degrees; positive right/up."""
    x = (center[0] - width/2)/focal
    y = (height/2 - center[1])/focal
    return math.degrees(math.atan2(x, 1)), math.degrees(math.atan2(y, math.hypot(x, 1)))
