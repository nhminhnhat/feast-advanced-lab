from feast import Entity, ValueType

customer_entity = Entity(
  name='customer',
  join_keys=['customerID'],
  value_type=ValueType.STRING,
  description='Mã định danh duy nhất của khách hàng'
)

