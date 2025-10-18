/// <reference path="../pb_data/types.d.ts" />
migrate((app) => {
  const collection = app.findCollectionByNameOrId("pbc_392670462")

  // add field
  collection.fields.addAt(4, new Field({
    "autogeneratePattern": "",
    "hidden": false,
    "id": "text724990059",
    "max": 0,
    "min": 0,
    "name": "title",
    "pattern": "",
    "presentable": false,
    "primaryKey": false,
    "required": false,
    "system": false,
    "type": "text"
  }))

  // add field
  collection.fields.addAt(5, new Field({
    "hidden": false,
    "id": "json1874629670",
    "maxSize": 0,
    "name": "tags",
    "presentable": false,
    "required": false,
    "system": false,
    "type": "json"
  }))

  // add field
  collection.fields.addAt(6, new Field({
    "hidden": false,
    "id": "file3248141125",
    "maxSelect": 1,
    "maxSize": 0,
    "mimeTypes": [],
    "name": "pitch_graph",
    "presentable": false,
    "protected": false,
    "required": false,
    "system": false,
    "thumbs": [],
    "type": "file"
  }))

  // add field
  collection.fields.addAt(7, new Field({
    "hidden": false,
    "id": "file431158867",
    "maxSelect": 1,
    "maxSize": 0,
    "mimeTypes": [],
    "name": "spectogram",
    "presentable": false,
    "protected": false,
    "required": false,
    "system": false,
    "thumbs": [],
    "type": "file"
  }))

  // add field
  collection.fields.addAt(8, new Field({
    "hidden": false,
    "id": "number2821628495",
    "max": null,
    "min": null,
    "name": "bpm",
    "onlyInt": false,
    "presentable": false,
    "required": false,
    "system": false,
    "type": "number"
  }))

  return app.save(collection)
}, (app) => {
  const collection = app.findCollectionByNameOrId("pbc_392670462")

  // remove field
  collection.fields.removeById("text724990059")

  // remove field
  collection.fields.removeById("json1874629670")

  // remove field
  collection.fields.removeById("file3248141125")

  // remove field
  collection.fields.removeById("file431158867")

  // remove field
  collection.fields.removeById("number2821628495")

  return app.save(collection)
})
