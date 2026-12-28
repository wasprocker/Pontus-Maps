// Optional Qt 5.1 desktop route. No GraphicsLib drawing, physical buffers,
// mode switching or display registers. Never move the main window.
struct ScreenListData {
    int refs,capacity,first,limit;
    void *entry[1];
};
struct Bounds { int x,y,right,bottom; };
typedef void (*GetScreens)(ScreenListData **);
typedef void *(*GetPrimary)();
typedef void *(*GetScreen)(void *);
typedef void (*ReadBounds)(void *,Bounds *);
typedef void (*RouteWindow)(void *,void *);
typedef void (*PlaceWindow)(void *,int,int,int,int);
class Second {
    QQuickView *view;
    void *target;
    GetScreens enumerate;
    GetPrimary primary;
    ReadBounds bounds;
    GetScreen screen;
    RouteWindow route;
    PlaceWindow place;
    bool resolve() {
        static HANDLE gui=0;
        if(!gui) gui=LoadLibraryW(L"\\Windows\\Qt5Gui.dll");
        if(!gui) return false;
        enumerate=(GetScreens)GetProcAddressW(gui,L"?screens@QGuiApplication@@SA?AV?$QList@PAVQScreen@@@@XZ");
        primary=(GetPrimary)GetProcAddressW(gui,L"?primaryScreen@QGuiApplication@@SAPAVQScreen@@XZ");
        bounds=(ReadBounds)GetProcAddressW(gui,L"?geometry@QScreen@@QBA?AVQRect@@XZ");
        screen=(GetScreen)GetProcAddressW(gui,L"?screen@QWindow@@QBAPAVQScreen@@XZ");
        route=(RouteWindow)GetProcAddressW(gui,L"?setScreen@QWindow@@QAAXPAVQScreen@@@Z");
        place=(PlaceWindow)GetProcAddressW(gui,L"?setGeometry@QWindow@@QAAXHHHH@Z");
        return enumerate && primary && bounds && screen && route && place;
    }
    void *candidate(int *count=0) {
        // Qt 5.1 QList<QScreen*> shares the application's list. Hold it
        // only within this GUI-thread operation, never over the event loop.
        ScreenListData *list=0;
        enumerate(&list);
        if(!list || list->refs<2) return 0;
        void *other=0;
        if(list->capacity>=1 && list->capacity<=1024 && list->first>=0 &&
           list->limit>=list->first && list->limit<=list->capacity) {
            if(count) *count=list->limit-list->first;
        }
        if(list->capacity>=2 && list->capacity<=1024 && list->first>=0 &&
           list->first<=list->capacity-2 && list->limit==list->first+2) {
            void **items=(void **)((unsigned char *)list+16)+list->first;
            void *main=primary();
            if(main && items[0]!=items[1]) {
                if(items[0]==main) other=items[1];
                else if(items[1]==main) other=items[0];
            }
        }
        __atomic_fetch_sub(&list->refs,1,__ATOMIC_RELEASE);
        return other;
    }
public:
    Second():view(0),target(0) {}
    int screenCount() {
        int count=-1;
        if(resolve()) candidate(&count);
        return count;
    }
    void hide() {
        if(target && view) view->window()->hide();
        if(target) image(0,0);
        target=0;
    }
    bool valid() {
        return target && view && candidate()==target && screen(view)==target && target!=primary();
    }
    void image(int id,int seq) {
        if(!view || !view->rootObject()) return;
        QObject *o=reinterpret_cast<QObject*>(view->rootObject());
        o->setProperty("wideId",QVariant(id));
        o->setProperty("wideSeq",QVariant(seq));
    }
    int start(const wchar_t *path,int id=0,int seq=0) {
        if(!resolve() || !ihu_file_exists(path)) return -1;
        void *other=candidate();
        if(!other) return -2;
        Bounds box={0,0,0,0};
        bounds(other,&box);
        if(box.x<0 || box.y<0 || box.x>8192 || box.y>8192 ||
           box.right!=box.x+639 || box.bottom!=box.y+479) return -3;
        if(!view) {
            void *block=ihu_alloc(1024);
            if(!block) return -4;
            view=new (block) QQuickView(0);
            view->setResizeMode(QQuickView::SizeRootObjectToView);
            view->setSource(QUrl::fromLocalFile(qs(path)));
        }
        if(!view->rootObject() || candidate()!=other) return -4;
        route(view,other);
        image(id,seq);
        if(seq) place(view,box.x,box.y,640,480);
        else place(view,box.x+192,box.y+162,256,156);
        target=other;
        if(!valid()) { target=0; return -5; }
        view->window()->show();
        if(!valid()) { hide(); return -5; }
        return 1;
    }
};
