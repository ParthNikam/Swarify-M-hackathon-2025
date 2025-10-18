/// <reference path="../pb_data/types.d.ts" />
migrate((app) => {
  const collection = app.findCollectionByNameOrId("pbc_392670462")

  // add field
  collection.fields.addAt(9, new Field({
    "hidden": false,
    "id": "json4224791533",
    "maxSize": 0,
    "name": "gradient_colors",
    "presentable": false,
    "required": false,
    "system": false,
    "type": "json"
  }))

  return app.save(collection)
}, (app) => {
  const collection = app.findCollectionByNameOrId("pbc_392670462")

  // remove field
  collection.fields.removeById("json4224791533")

  return app.save(collection)
})
