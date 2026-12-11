class StravaError(Exception):
    pass


class StravaUnauthorized(StravaError):
    def __init__(self, *args):
        message = "Unauthorized connection to Strava API."
        super().__init__(message, *args)


class StravaRateLimited(StravaError):
    def __init__(self, *args):
        message = "Rate limit exceeded for Strava API."
        super().__init__(message, *args)
