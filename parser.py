import os;
import ast
from os import path

# Decorator	        AST representation
# @login_required	ast.Name
# @jwt_required()	ast.Call
# @app.route()	    ast.Call containing ast.Attribute

SKIPPED_FOLDERS = {".git", ".venv", "venv", "env", "__pycache__", "node_modules", ".secureflow"}

KNOWN_DECORATORS = {
    "login_required", "jwt_required", "fresh_jwt_required", "token_required",
    "auth_required", "admin_required", "roles_required", "role_required",
    "permission_required", "requires_auth", "verify_jwt_in_request",
}

MUTATING_METHODS = {"POST", "PUT", "DELETE", "PATCH"}

PUBLIC_FUNCTION_NAMES = {"index", "home", "login", "logout", "register", "signup", "health", "static"}


def parse_input(path):

    found = []
    count = 0
    for dir, subdirs, files in os.walk(path):
        subdirs[:] = [d for d in subdirs if d not in SKIPPED_FOLDERS]
        for file in files:
            if file.endswith(".py"):
                found.append(os.path.join(dir, file))
                count += 1
    if not found:
        print("No Python files found in the specified directory.")
    else:
        for found_file in found:
                            routes = find_routes(found_file)
                            if routes:
                                print(f"Routes found in {found_file}:")
                                for route_path, route in routes:
                                    print(f"  - {route_path}")
                                    protections = protection(route)
                                    if not protections and not is_public_function(route):
                                        print(f"    Protections: []")
                                        severity_level = severity(route)
                                        print(f"    Severity: {severity_level}")
                                    else:
                                        print(f"    Protections: {protections}")
                            else:
                                print(f"No routes found in {found_file}.")
                                return found
                            
    return found

def find_routes(file):
    routes = []
    ast_tree = ast.parse(open(file).read())
    for node in ast.walk(ast_tree):
        if isinstance(node, ast.FunctionDef):
            for decorator in node.decorator_list:
                if (
                isinstance(decorator, ast.Call)
                and isinstance(decorator.func, ast.Attribute)  # for '.' decorator syntax like @app.route or @bp.route
                and decorator.func.attr == "route"
                and decorator.args
                and isinstance(decorator.args[0], ast.Constant)
            ):
                    route_path = decorator.args[0].value
                    if route_path:
                            routes.append((route_path, node))
    return routes

def protection(route):
    protections = []
    route_seen = False
    for decorator in route.decorator_list:
            if protection_after_route(decorator):
                 route_seen = True
                 continue  # Skip the @app.route decorator itself
                
            if route_seen:
                    if (isinstance(decorator, ast.Name) 
                    and decorator.id in KNOWN_DECORATORS):
                        protections.append(decorator.id)
                    elif (
                        isinstance(decorator, ast.Call)
                        and isinstance(decorator.func, ast.Name)
                        and decorator.func.id in KNOWN_DECORATORS
                    ):
                        protections.append(decorator.func.id)
                    elif (isinstance(decorator, ast.Attribute)
                        and decorator.attr in KNOWN_DECORATORS):
                        protections.append(decorator.attr)
    return protections

def protection_after_route(decorator):
        return (
                isinstance(decorator, ast.Call)
                and isinstance(decorator.func, ast.Attribute)
                and decorator.func.attr == "route"
            )

def severity(route):
        for decorator in route.decorator_list:
             if (isinstance(decorator, ast.Call)):
                for keyword in decorator.keywords:
                    if (keyword.arg == "methods" 
                    and isinstance(keyword.value, ast.List)):
                        for method in keyword.value.elts:
                            if (isinstance(method, ast.Constant) 
                            and method.value in MUTATING_METHODS):
                                return "High"
        return "Low"

def is_public_function(route):
        return route.name in PUBLIC_FUNCTION_NAMES

#def find_decorators():
    # decorators = ["audit", "route", "login_required", "cache"]
    # objects = enumerate(decorators)
    # route_index = None
    # dec_after_route = []
    # for i, decorator in objects:
    #     if decorator == "route":
    #         route_index = i
    # dec_after_route = decorators[route_index + 1:] if route_index is not None else []
    # if any(decorator in KNOWN_DECORATORS for decorator in dec_after_route):
    #         return True
    # else:
    #     return False


#def test_parse_input(path):
        # found = []
        # for dir, subdirs, files in os.walk(path):
        #     subdirs[:] = [d for d in subdirs if d not in SKIPPED_FOLDERS]
        #     for file in files:
        #         if file.endswith(".py"):
        #             found.append(os.path.join(dir, file))

        # if not found:
        #     print("No Python files found in the specified directory.")
        #     return []

        # routes_found = []
        # for found_file in found:
        #     routes = find_routes(found_file)
        #     if routes:
        #         print(f"Routes found in {found_file}:")
        #         for route in routes:
        #             routes_found.append(route)
        #     else:
        #         print(f"No routes found in {found_file}.")

        # return routes_found

# def test_find_decorators(directory):
        # routes = test_parse_input(directory)
        # for route_path, route in routes:
        #     protections = protection(route)
        #     print(f"Protections found for route {route_path}: {protections}")