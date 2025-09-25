import { Breadcrumb, BreadcrumbItem, BreadcrumbLink, BreadcrumbList, BreadcrumbPage, BreadcrumbSeparator } from './ui/breadcrumb';

interface ContextHeaderProps {
  currentModule: string;
  currentArticle?: string;
}

export function ContextHeader({ 
  currentModule, 
  currentArticle
}: ContextHeaderProps) {

  const moduleNames = {
    'swift-c': 'Clinical',
    'swift-r': 'Radiology', 
    'swift-g': 'Guidelines'
  };





  return (
    <div className="h-14 bg-background/95 backdrop-blur-sm border-b border-border flex items-center justify-between px-6 sticky top-0 z-10">
        {/* Left Section - Breadcrumbs */}
        <div className="flex items-center space-x-4">
          <Breadcrumb>
            <BreadcrumbList>
              <BreadcrumbItem>
                <BreadcrumbLink href="#" className="clinical-data">
                  SWIFT
                </BreadcrumbLink>
              </BreadcrumbItem>
              <BreadcrumbSeparator />
              <BreadcrumbItem>
                <BreadcrumbLink href="#" className="clinical-data">
                  {moduleNames[currentModule as keyof typeof moduleNames] || 'Dashboard'}
                </BreadcrumbLink>
              </BreadcrumbItem>
              {currentArticle && (
                <>
                  <BreadcrumbSeparator />
                  <BreadcrumbItem>
                    <BreadcrumbPage className="clinical-data max-w-48 truncate">
                      {currentArticle}
                    </BreadcrumbPage>
                  </BreadcrumbItem>
                </>
              )}
            </BreadcrumbList>
          </Breadcrumb>
        </div>



        {/* Right Section - Empty for now */}
        <div className="flex items-center space-x-2">
        </div>
    </div>
  );
}