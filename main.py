# -*- coding: utf-8 -*-
from controllers.ode_controller import ODEController
from views.main_window import MainWindow


def main():
    controller = ODEController()
    app = MainWindow(controller)
    app.mainloop()


if __name__ == "__main__":
    main()
