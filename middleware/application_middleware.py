"""
Auto-generated middleware file
Contains middleware functions and groups defined in the collection
"""

import os
from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from typing import Callable, List, Dict, Any
import jwt
from clerk_backend_api import Clerk
from clerk_backend_api.security.types import AuthenticateRequestOptions
import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


# Middleware: Request Logger Middleware
# Slug: request_logger_middleware
async def request_logger_middleware(request: Request) -> Dict[str, Any]:
    """
    Request Logger Middleware
    Generated from middleware ID: mid_e43681069a404253b169d957a71a34e1
    """
    try:
        import os
        import time
        import logging
        import json
        from fastapi import FastAPI, Request, Response
        from typing import Dict, Any

        # Configure logging
        logging.basicConfig(level=logging.INFO)
        logger = logging.getLogger(__name__)

        def setup_request_logger_middleware(app: FastAPI) -> FastAPI:
            """
            Setup Request Logger middleware with configurable logging fields
            """

            # Get configuration from environment variables
            log_method = os.getenv("REQUEST_LOG_METHOD", "true").lower() == "true"
            log_status = os.getenv("REQUEST_LOG_STATUS", "true").lower() == "true"
            log_headers = os.getenv("REQUEST_LOG_HEADERS", "false").lower() == "true"
            log_body = os.getenv("REQUEST_LOG_BODY", "false").lower() == "true"
            log_url = os.getenv("REQUEST_LOG_URL", "true").lower() == "true"
            log_response_time = (
                os.getenv("REQUEST_LOG_RESPONSE_TIME", "true").lower() == "true"
            )
            log_query_params = (
                os.getenv("REQUEST_LOG_QUERY_PARAMS", "false").lower() == "true"
            )
            log_level = os.getenv("REQUEST_LOG_LEVEL", "INFO").upper()

            # Set log level
            numeric_level = getattr(logging, log_level, logging.INFO)
            logger.setLevel(numeric_level)

            @app.middleware("http")
            async def request_logger_middleware(request: Request, call_next):
                # Record start time
                start_time = time.time()

                # Extract request information
                method = request.method
                url = str(request.url)
                path = request.url.path
                query_params = dict(request.query_params)
                headers = dict(request.headers)

                # Get request body if needed
                body = None
                if log_body and request.method in ["POST", "PUT", "PATCH"]:
                    try:
                        body_bytes = await request.body()
                        if body_bytes:
                            body = body_bytes.decode("utf-8")
                            # Try to parse as JSON for better formatting
                            try:
                                body = json.loads(body)
                            except json.JSONDecodeError:
                                pass  # Keep as string if not valid JSON
                    except Exception:
                        body = "[Unable to read body]"

                # Process request
                response = await call_next(request)

                # Calculate response time
                process_time = time.time() - start_time
                response_time_ms = round(process_time * 1000, 3)

                # Build log message components
                log_parts = []

                if log_method:
                    log_parts.append(method)

                if log_url:
                    log_parts.append(path)

                if log_status:
                    log_parts.append(str(response.status_code))

                if log_response_time:
                    log_parts.append(f"{response_time_ms} ms")

                # Add additional info if enabled
                additional_info = []

                if log_query_params and query_params:
                    additional_info.append(f"query={query_params}")

                if log_headers and headers:
                    # Filter sensitive headers
                    filtered_headers = {
                        k: v
                        for k, v in headers.items()
                        if k.lower() not in ["authorization", "cookie", "x-api-key"]
                    }
                    if filtered_headers:
                        additional_info.append(f"headers={filtered_headers}")

                if log_body and body is not None:
                    # Truncate large bodies
                    body_str = str(body)
                    if len(body_str) > 500:
                        body_str = body_str[:500] + "... [truncated]"
                    additional_info.append(f"body={body_str}")

                # Combine all parts
                log_message = " ".join(log_parts)
                if additional_info:
                    log_message += " - " + " | ".join(additional_info)

                # Log the request
                if response.status_code >= 500:
                    logger.error(log_message)
                elif response.status_code >= 400:
                    logger.warning(log_message)
                else:
                    logger.info(log_message)

                # Add response time header
                response.headers["X-Process-Time"] = str(response_time_ms)

                return response

            return app

        return {}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Middleware error: {str(e)}")


# Middleware: Decrypt Token Middleware
# Slug: decrypt_token_middleware
async def decrypt_token_middleware(request: Request) -> Dict[str, Any]:
    """
    Decrypt Token Middleware
    Generated from middleware ID: mid_a936f6d3f2464f3294591953f6a4a7e3
    """
    try:
        # Authorization:Bearer <token> = request.headers.get('Authorization')

        import os
        import jwt
        from typing import Optional
        from fastapi import FastAPI, Request
        from starlette.middleware.base import BaseHTTPMiddleware
        from loguru import logger
        from sqlalchemy import text

        DECRYPTION_KEY_ID = os.getenv(
            "DECRYPTION_KEY_ID", ""
        )  # placeholder (unused for now)
        DECRYPTION_STRING = os.getenv("DECRYPTION_STRING", "")
        TABLE_NAME = os.getenv("TABLE_NAME", "{{TABLE_NAME}}")
        COLUMN_NAME = os.getenv("COLUMN_NAME", "{{COLUMN_NAME}}")
        ALGORITHM = os.getenv("DECRYPT_ALGORITHM", "HS256")
        KEY_NAME = os.getenv("KEY_NAME", "{{KEY_NAME}}")

        class DecryptTokenMiddleware(BaseHTTPMiddleware):
            async def dispatch(self, request: Request, call_next):
                try:
                    auth_header: Optional[str] = request.headers.get("Authorization")
                    if not auth_header or not auth_header.startswith("Bearer "):
                        return await call_next(request)
                    token = auth_header.split(" ", 1)[1].strip()

                    # Use provided string secret for decoding
                    secret_value: Optional[str] = DECRYPTION_STRING or None
                    if not secret_value:
                        logger.warning(
                            "DecryptTokenMiddleware: DECRYPTION_STRING is empty; skipping decode"
                        )
                        return await call_next(request)

                    try:
                        decoded_payload = jwt.decode(
                            token,
                            secret_value,
                            algorithms=[ALGORITHM],
                        )
                        setattr(request.state, "decoded_token", decoded_payload)
                        try:
                            if KEY_NAME:
                                key_val = decoded_payload.get(KEY_NAME)
                                setattr(request.state, "decoded_key_name", KEY_NAME)
                                setattr(request.state, "decoded_key_value", key_val)

                                # Fetch a record where COLUMN_NAME equals the decoded claim value
                                if key_val is not None:
                                    session_factory = (
                                        request.app.container.session_factory
                                    )
                                    async with session_factory() as session:
                                        stmt2 = text(
                                            f"SELECT * FROM {TABLE_NAME} WHERE {COLUMN_NAME} = :val LIMIT 1"
                                        )
                                        result2 = await session.execute(
                                            stmt2, {"val": str(key_val)}
                                        )
                                        row2 = result2.mappings().first()
                                        if row2:
                                            setattr(
                                                request.state,
                                                "matched_record",
                                                dict(row2),
                                            )
                        except Exception:
                            pass
                    except jwt.ExpiredSignatureError:
                        logger.warning("DecryptTokenMiddleware: token expired")
                    except jwt.InvalidTokenError:
                        logger.warning("DecryptTokenMiddleware: invalid token")
                except Exception as e:
                    logger.exception(e)
                return await call_next(request)

        return {}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Middleware error: {str(e)}")


# Middleware: CORS Middleware
# Slug: cors_middleware
async def cors_middleware(request: Request) -> Dict[str, Any]:
    """
    CORS Middleware
    Generated from middleware ID: mid_eb337c78e515401ebd505563712d49dd
    """
    try:

        def setup_cors_middleware(app: FastAPI):
            """
            Setup CORS middleware with configuration from environment variables
            """

            # Get CORS configuration from environment variables
            origins = os.getenv("CORS_ORIGIN", "*").split(",")
            methods = os.getenv("CORS_METHOD", "GET,POST,PUT,DELETE,OPTIONS").split(",")
            allowed_headers = os.getenv("CORS_HEADERS", "*").split(",")
            exposed_headers = (
                os.getenv("CORS_EXPOSED_HEADERS", "").split(",")
                if os.getenv("CORS_EXPOSED_HEADERS")
                else []
            )
            credentials = os.getenv("CORS_CREDENTIALS", "false").lower() == "true"
            max_age = int(os.getenv("CORS_MAX_AGE", "3600"))

            # Add CORS middleware
            app.add_middleware(
                CORSMiddleware,
                allow_origins=origins,
                allow_credentials=credentials,
                allow_methods=methods,
                allow_headers=allowed_headers,
                expose_headers=exposed_headers,
                max_age=max_age,
            )

            return app

        return {}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Middleware error: {str(e)}")


# Middleware Group Dependency Functions


async def default_dependency(request: Request) -> Dict[str, Any]:
    """
    Dependency function for middleware group: default
    Executes all middlewares in the group in sequence
    """
    result = {}

    # Execute decrypt_token_middleware
    middleware_result = await decrypt_token_middleware(request)
    if isinstance(middleware_result, dict):
        result.update(middleware_result)
        # Store middleware variables in request.state for API handlers to access
        for key, value in middleware_result.items():
            setattr(request.state, key, value)

    # Execute request_logger_middleware
    middleware_result = await request_logger_middleware(request)
    if isinstance(middleware_result, dict):
        result.update(middleware_result)
        # Store middleware variables in request.state for API handlers to access
        for key, value in middleware_result.items():
            setattr(request.state, key, value)

    # Execute cors_middleware
    middleware_result = await cors_middleware(request)
    if isinstance(middleware_result, dict):
        result.update(middleware_result)
        # Store middleware variables in request.state for API handlers to access
        for key, value in middleware_result.items():
            setattr(request.state, key, value)

    return result
