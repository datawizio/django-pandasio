from django.core.exceptions import ValidationError
from django.core.validators import deconstructible
from django.core import validators as django_validators


class BaseValidator(django_validators.BaseValidator):

    def get_valid_data(self, data):
        raise NotImplemented


@deconstructible
class MaxValueValidator(BaseValidator):

    message = 'Ensure column values are less than or equal to %(limit_value)s'
    code = 'max_value'

    def get_valid_data(self, data):
        return data[data <= self.limit_value]

    def compare(self, a, b):
        return (a > b).any()


@deconstructible
class MinValueValidator(BaseValidator):

    message = 'Ensure column values are greater than or equal to %(limit_value)s'
    code = 'min_value'

    def get_valid_data(self, data):
        return data[data >= self.limit_value]

    def compare(self, a, b):
        return (a < b).any()


@deconstructible
class MinLengthValidator(BaseValidator):

    message = 'Ensure column values length are greater than or equal to %(limit_value)s'
    code = 'min_length'

    def get_valid_data(self, data):
        return data[self.clean(data) >= self.limit_value]

    def compare(self, a, b):
        return (a < b).any()

    def clean(self, x):
        return x.str.len()


@deconstructible
class MaxLengthValidator(BaseValidator):

    message = 'Ensure column values length are less than or equal to %(limit_value)s'
    code = 'max_length'

    def get_valid_data(self, data):
        return data[self.clean(data) <= self.limit_value]

    def compare(self, a, b):
        return (a > b).any()

    def clean(self, x):
        return x.str.len()


class UniqueTogetherValidator(BaseValidator):
    message = "Duplicates found in “%(limit_value)s”: each value must be unique."
    code = "duplicated"

    def __init__(self, limit_value: list | tuple, message=None, *, visible_names: list | tuple = ()) -> None:
        """
        Many fields could have another `source` and the user would see different names in warning
        To avoid this, we use the `visible_names` variable
        (Use system columns to validate, but show them with client names)
        """
        self.visible_names = tuple(visible_names or ())
        names = ", ".join(str(name) for name in (self.visible_names or limit_value))
        if message is None:
            message = f"Duplicates found in “{names}”: each value must be unique."
        super().__init__(limit_value, message)

    def __call__(self, value):
        if self.compare(self.clean(value), self.limit_value):
            raise ValidationError(self.message, code=self.code)

    def get_valid_data(self, data):
        return data[~data.duplicated(subset=self.limit_value)]

    def compare(self, a, b):
        return a.duplicated(subset=b).any()
