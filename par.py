from datetime import datetime


def permission(req_permission):
    def decorator(func):
        def warper(permission, *args, **kwargs):
            start = datetime.now()
            if permission != req_permission:
                print("Permission denied")
                return None
            print("Permission granted")
            end = datetime.now()
            print(end - start)
            return func(*args, **kwargs)
        return warper
    return decorator

@permission("Admin")
def some_view(a,b):
    return a+b

print(some_view("Admin", 1, 2))

x = [1,5,8,7,6,3,1]
def dup_number(x):
    seen = set()
    result = []

    for i in x:
        if i not in seen:
            result.append(i)
        else:
            seen.add(i)
    return seen

print(dup_number(x))