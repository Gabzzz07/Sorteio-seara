from urllib.parse import urlsplit, urlunsplit

from django.conf import settings
from storages.backends.s3 import S3Storage


class MinioStorage(S3Storage):

    def url(self, name, parameters=None, expire=None, http_method=None):
        url = super().url(
            name,
            parameters=parameters,
            expire=expire,
            http_method=http_method,
        )

        public_endpoint = urlsplit(settings.MINIO_PUBLIC_ENDPOINT)
        generated_url = urlsplit(url)

        return urlunsplit((
            public_endpoint.scheme,
            public_endpoint.netloc,
            generated_url.path,
            generated_url.query,
            generated_url.fragment,
        ))


class CupomStorage(MinioStorage):

    def __init__(self, **kwargs):
        kwargs.setdefault("bucket_name", "cupom")
        super().__init__(**kwargs)


class RulesStorage(MinioStorage):

    def __init__(self, **kwargs):
        kwargs.setdefault("bucket_name", "rules")
        super().__init__(**kwargs)