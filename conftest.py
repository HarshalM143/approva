import os
os.environ["DATABASE_URL"] = "sqlite:///./test_approva.db"
os.environ["SECRET_KEY"] = "test-secret-key-that-is-long-enough-for-tests"
os.environ["APP_ENV"] = "test"
