from django.urls import path
from portfolio_api.admin import portfolio_admin
from portfolio_api.views import PortfolioView, resume, profile_photo, project_image, frontend, frontend_asset, favicon

urlpatterns = [
    path("admin/", portfolio_admin.urls),
    path("api/portfolio/", PortfolioView.as_view(), name="portfolio"),
    path("media/resume/", resume, name="resume"),
    path("media/profile-photo/", profile_photo, name="profile-photo"),
    path("media/project/<slug:slug>/", project_image, name="project-image"),
    path("Vinod-Prajapati-Resume.pdf", resume),
    path("favicon.svg", favicon),
    path("assets/<str:filename>", frontend_asset),
    path("", frontend, name="frontend"),
]
