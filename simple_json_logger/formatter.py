import logging
try:
    from logging import _levelToName
except ImportError:  # pragma: no cover
    from logging import _levelNames as _levelToName

import traceback
from datetime import datetime
from inspect import istraceback


DATETIME_FORMAT = '%Y-%m-%dT%H:%M:%S.%f'

LOGGED_AT_FIELDNAME = 'logged_at'
LINE_NUMBER_FIELDNAME = 'line_number'
FUNCTION_NAME_FIELDNAME = 'function'
LOG_LEVEL_FIELDNAME = 'level'
MSG_FIELDNAME = 'msg'
FILE_PATH_FIELDNAME = 'file_path'


class JsonFormatter(logging.Formatter):
    level_to_name_mapping = _levelToName

    def __init__(self, serializer):
        super(JsonFormatter, self).__init__()
        self.serializer = serializer

    @staticmethod
    def _default_json_handler(obj):
        if isinstance(obj, datetime):
            return obj.strftime(DATETIME_FORMAT)
        elif istraceback(obj):
            tb = ''.join(traceback.format_tb(obj))
            return tb.strip().split('\n')
        elif isinstance(obj, Exception):
            return "Exception: %s" % str(obj)
        elif callable(obj):
            return obj()
        return str(obj)

    def format(self, record):
        """TODO: Implement this function"""
        log_data = {
            LOGGED_AT_FIELDNAME: datetime.fromtimestamp(record.created),
            LOG_LEVEL_FIELDNAME: self.level_to_name_mapping.get(record.levelno, record.levelname),
            MSG_FIELDNAME: record.getMessage(),
            FILE_PATH_FIELDNAME: record.pathname,
            LINE_NUMBER_FIELDNAME: record.lineno,
            FUNCTION_NAME_FIELDNAME: record.funcName
        }
    
        # Add exception info if present
        if record.exc_info:
            log_data['exc_info'] = record.exc_info
    
        return self.serializer(log_data, default=self._default_json_handler)
