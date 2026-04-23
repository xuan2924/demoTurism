from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from Backend.utils.exception import (
    general_exception_handler,
    http_exception_handler,
    integrity_error_handler,
    request_validation_exception_handler,
    sqlalchemy_error_handler,
)


def register_exception_handlers(app: FastAPI):
    """
    注册异常处理函数:子类在前,具体在前
    """
    app.add_exception_handler(HTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, request_validation_exception_handler)
    app.add_exception_handler(IntegrityError, integrity_error_handler)
    app.add_exception_handler(SQLAlchemyError, sqlalchemy_error_handler)
    app.add_exception_handler(Exception, general_exception_handler)
