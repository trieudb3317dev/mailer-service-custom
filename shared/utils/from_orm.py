def _to_pydantic(model_cls, orm_obj):
    """Convert an ORM object to a Pydantic model instance compatible with
    either Pydantic v1 (from_orm) or v2 (model_validate with from_attributes).
    """
    # Pydantic v2 exposes model_validate
    if hasattr(model_cls, "model_validate"):
        try:
            return model_cls.model_validate(orm_obj, from_attributes=True)
        except TypeError:
            # fallback if signature differs
            return model_cls.model_validate(orm_obj)

    # Pydantic v1
    if hasattr(model_cls, "from_orm"):
        return model_cls.from_orm(orm_obj)

    # Last-resort: build dict from common attribute names
    field_names = getattr(model_cls, "__fields__", {}).keys()
    data = {name: getattr(orm_obj, name, None) for name in field_names}
    return model_cls(**data)


# __all__ = ["_to_pydantic"]
