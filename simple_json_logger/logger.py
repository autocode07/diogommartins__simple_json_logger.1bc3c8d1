import sys
import json
import logging

from .formatter import JsonFormatter


class StdoutFilter(logging.Filter):
    def filter(self, rec):
        return rec.levelno in (logging.DEBUG, logging.INFO)


class LogRecord(logging.LogRecord):
    def __init__(self, name, level, pathname, lineno,
                 msg, args, exc_info, func=None, sinfo=None, **kwargs):
        super(LogRecord, self).__init__(name, level, pathname, lineno, msg,
                                        args, exc_info, func, sinfo)
        self.extra = kwargs['extra']
        self.flatten = kwargs['flatten']
        self.serializer_kwargs = kwargs['serializer_kwargs']


class JsonLogger(logging.Logger):
    def __init__(self, name='json_logger',
                 level=logging.DEBUG,
                 serializer=json.dumps,
                 stream=None,
                 flatten=False,
                 serializer_kwargs=None,
                 extra=None):
        """
        :type name: str
        :type level: int
        :type serializer: callable
        :param flatten: Same as passing flatten=True to all log method calls
        :type serializer_kwargs: dict
        :param serializer_kwargs: Arguments to be passed when calling serializer
        :type extra: dict
        :param extra: Items to be inserted on every logged messages.
        """
        super(JsonLogger, self).__init__(name, level)
        self.serializer = serializer
        self.flatten = flatten

        if serializer_kwargs is None:
            serializer_kwargs = {}
        self.serializer_kwargs = serializer_kwargs

        if extra is None:
            extra = {}
        self.extra = extra

        if stream:
            handler = self._make_handler(level=level, stream=stream)
            self.addHandler(handler)
        else:
            self.addHandler(self._stdout_handler)
            self.addHandler(self._stderr_handler)

    @property
    def _stdout_handler(self):
        """
        :rtype: logging.StreamHandler
        """
        handler = self._make_handler(level=logging.DEBUG, stream=sys.stdout)
        handler.addFilter(StdoutFilter())
        return handler

    @property
    def _stderr_handler(self):
        """
        :rtype: logging.StreamHandler
        """
        return self._make_handler(level=logging.WARNING, stream=sys.stderr)

    def _make_handler(self, level, stream):
        """
        :rtype: logging.StreamHandler
        """
        handler = logging.StreamHandler(stream)
        handler.setLevel(level)
        handler.setFormatter(JsonFormatter(self.serializer))

        return handler

    def _log(self, level, msg, args, exc_info=None, extra=None, stack_info=
        False, flatten=False, serializer_kwargs={}):
        """
        Low-level logging routine which creates a LogRecord and then calls
        all the handlers of this logger to handle the record.

        Overwritten to properly handle log methods kwargs
        """
        if self.isEnabledFor(level):
            # Merge instance extra with method extra
            merged_extra = self.extra.copy()
            if extra:
                merged_extra.update(extra)
        
            # Use method flatten if provided, otherwise use instance flatten
            merged_flatten = flatten or self.flatten
        
            # Merge instance serializer_kwargs with method serializer_kwargs
            merged_serializer_kwargs = self.serializer_kwargs.copy()
            merged_serializer_kwargs.update(serializer_kwargs)
        
            # Find the caller frame
            fn, lno, func, sinfo = self.findCaller(stack_info)
        
            # Create custom LogRecord with additional kwargs
            record = LogRecord(self.name, level, fn, lno, msg, args, exc_info, func, sinfo,
                              extra=merged_extra, flatten=merged_flatten, 
                              serializer_kwargs=merged_serializer_kwargs)
        
            # Handle the record with all handlers
            self.handle(record)
