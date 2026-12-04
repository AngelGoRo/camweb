/**-------------------------------------------------------------------------------------------------------------------
*
* @file       UnitTests_CamWeb.cpp
*
* @class      UNITTESTS_CAMWEB
* @brief      CamWeb unit tests application
* @ingroup    TESTS
*
* @copyright  EndoraSoft. All rights reserved.
*
* @cond
* Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated
* documentation files(the "Software"), to deal in the Software without restriction, including without limitation
* the rights to use, copy, modify, merge, publish, distribute, sublicense, and/ or sell copies of the Software,
* and to permit persons to whom the Software is furnished to do so, subject to the following conditions:
*
* The above copyright notice and this permission notice shall be included in all copies or substantial portions of
* the Software.
*
* THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO
* THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.IN NO EVENT SHALL THE
* AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT,
* TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
* SOFTWARE.
* @endcond
*
* --------------------------------------------------------------------------------------------------------------------*/
/*---- PRECOMPILATION INCLUDES ---------------------------------------------------------------------------------------*/

#include "GEN_Defines.h"


/*---- INCLUDES ------------------------------------------------------------------------------------------------------*/

#include "UnitTests_CamWeb.h"

#ifdef GOOGLETEST_ACTIVE
#include "gtest/gtest.h"
#endif

#include "VersionFrameWork.h"

#include "XThreadListNonPreemptive.h"


/*---- PRECOMPILATION INCLUDES ---------------------------------------------------------------------------------------*/

#include "GEN_Control.h"


/*---- GENERAL VARIABLE ----------------------------------------------------------------------------------------------*/

APPLICATIONCREATEINSTANCE(UNITTESTS_CAMWEB, unittests)


/*---- CLASS MEMBERS -------------------------------------------------------------------------------------------------*/


/**-------------------------------------------------------------------------------------------------------------------
*
* @fn         UNITTESTS_CAMWEB::UNITTESTS_CAMWEB()
* @brief      Constructor of class.
* @ingroup    TESTS
*
* @return     Does not return anything.
*
* --------------------------------------------------------------------------------------------------------------------*/
UNITTESTS_CAMWEB::UNITTESTS_CAMWEB()
{
  Clean();
}


/**-------------------------------------------------------------------------------------------------------------------
*
* @fn         UNITTESTS_CAMWEB::~UNITTESTS_CAMWEB()
* @brief      Destructor of class.
* @ingroup    TESTS
*
* @return     Does not return anything.
*
* --------------------------------------------------------------------------------------------------------------------*/
UNITTESTS_CAMWEB::~UNITTESTS_CAMWEB()
{
  Clean();
}


/**-------------------------------------------------------------------------------------------------------------------
*
* @fn         bool UNITTESTS_CAMWEB::AppProc_Ini()
* @brief      Initializes the application process. GEN runs the Google Test tests (RUN_ALL_TESTS) right after it.
* @ingroup    TESTS
*
* @return     bool : true if it is successful.
*
* --------------------------------------------------------------------------------------------------------------------*/
bool UNITTESTS_CAMWEB::AppProc_Ini()
{
  GEN_SET_VERSION(APPLICATION_NAMEAPP, APPLICATION_NAMEFILE, APPLICATION_VERSION, APPLICATION_SUBVERSION, APPLICATION_SUBVERSIONERR, APPLICATION_OWNER, APPLICATION_YEAROFCREATION)

  XTRACE_SETAPPLICATIONNAME(APPLICATION_NAMEAPP);
  XTRACE_SETAPPLICATIONVERSION(APPLICATION_VERSION, APPLICATION_SUBVERSION, APPLICATION_SUBVERSIONERR);

  // Root = Tests/UnitTests/assets: GEN keeps the deepest "assets" folder above the executable.
  GEN_XPATHSMANAGER.AdjustRootPathDefault(APPLICATION_DIRECTORYMAIN);

  return true;
}


/**-------------------------------------------------------------------------------------------------------------------
*
* @fn         bool UNITTESTS_CAMWEB::AppProc_FirstUpdate()
* @brief      Executes the first application update.
* @ingroup    TESTS
*
* @return     bool : true if it is successful.
*
* --------------------------------------------------------------------------------------------------------------------*/
bool UNITTESTS_CAMWEB::AppProc_FirstUpdate()
{
  return true;
}


/**-------------------------------------------------------------------------------------------------------------------
*
* @fn         bool UNITTESTS_CAMWEB::AppProc_Update()
* @brief      Executes the application update cycle: there is none, the tests run once.
* @ingroup    TESTS
*
* @return     bool : true if it is successful.
*
* --------------------------------------------------------------------------------------------------------------------*/
bool UNITTESTS_CAMWEB::AppProc_Update()
{
  return false;
}


/**-------------------------------------------------------------------------------------------------------------------
*
* @fn         bool UNITTESTS_CAMWEB::AppProc_LastUpdate()
* @brief      App Proc Last Update. Returns true so that APPFLOWBASE::End() calls AppProc_End() (same as the GEN
*             unit tests applications).
* @ingroup    TESTS
*
* @return     bool : true if it is successful.
*
* --------------------------------------------------------------------------------------------------------------------*/
bool UNITTESTS_CAMWEB::AppProc_LastUpdate()
{
  return true;
}


/**-------------------------------------------------------------------------------------------------------------------
*
* @fn         bool UNITTESTS_CAMWEB::AppProc_End()
* @brief      Ends the application process. Frees the XTHREADLISTNONPREEMPTIVE singleton, which the GEN shutdown
*             does not free (same as the GEN unit tests applications).
* @ingroup    TESTS
*
* @return     bool : true if it is successful.
*
* --------------------------------------------------------------------------------------------------------------------*/
bool UNITTESTS_CAMWEB::AppProc_End()
{
  XTHREADLISTNONPREEMPTIVE::DelInstance();

  return true;
}


/**-------------------------------------------------------------------------------------------------------------------
*
* @fn         void UNITTESTS_CAMWEB::Clean()
* @brief      Cleans the object internal state.
* @ingroup    TESTS
*
* @return     void : does not return anything.
*
* --------------------------------------------------------------------------------------------------------------------*/
void UNITTESTS_CAMWEB::Clean()
{

}
