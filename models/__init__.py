from models.item import ItemModel
from models.store import StoreModel
from models.tags import TagModel
from models.item_tags import ItemTags
from models.user import UserModel



##Its primary purpose is to simplify your import paths. Instead of your code being littered with long, confusing paths like:
##from models.store import StoreModel
##from models.item import ItemModel

##You can now just write:
##from models import StoreModel, ItemModel

##It acts as a central registry. It tells Python: "Whenever someone tries to import from the models folder, look in here to find what is available."

##2. How it works "Under the Hood"
##When you put those imports inside models/__init__.py, you are essentially "pulling" the classes from their individual files and "re-exporting" them from the package level.