/**-------------------------------------------------------------------------------------------------------------------
*
* @file       UnitTests_CamWeb_CFG.cpp
*
* @class      UNITTESTS_CAMWEB_CFG
* @brief      CamWeb unit tests: configuration (CAMWEB_CFG)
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

#include "UnitTests_CamWeb_CFG.h"

#ifdef GOOGLETEST_ACTIVE
#include "gtest/gtest.h"
#endif

#include "XFactory.h"
#include "XDir.h"
#include "XPath.h"
#include "XPathsManager.h"

#include "CamWeb_CFG.h"


/*---- PRECOMPILATION INCLUDES ---------------------------------------------------------------------------------------*/

#include "GEN_Control.h"


/*---- GENERAL VARIABLE ----------------------------------------------------------------------------------------------*/


/*---- CLASS MEMBERS -------------------------------------------------------------------------------------------------*/


#ifdef GOOGLETEST_ACTIVE
namespace TEST_CAMWEB_CFG
{


/**-------------------------------------------------------------------------------------------------------------------
*
* @fn         bool LoadCopy(CAMWEB_CFG& cfg, XCHAR* relativepath)
* @brief      Loads into cfg a copy of an ini file. The copy is needed because XFILECFG::Load() opens the file for
*             writing and XFILEINI::Close() writes it back (and creates it if it does not exist): loading the
*             original would rewrite the repository files on every run.
* @ingroup    TESTS
*
* @param[in]  cfg          : configuration to load (DoVariableMapping + DoDefault + Load, like XFILECFG::Ini without
*                            the final Save).
* @param[in]  relativepath : path of the ini file, relative to the root (Tests/UnitTests/assets).
*
* @return     bool : true if the copy exists and has been loaded.
*
* --------------------------------------------------------------------------------------------------------------------*/
static bool LoadCopy(CAMWEB_CFG& cfg, XCHAR* relativepath)
{
  XDIR* xdir = GEN_XFACTORY.Create_Dir();
  if(!xdir) return false;

  XPATH xpathroot;
  XPATH xpathsource;
  XPATH xpathdirtmp;
  XPATH xpathcopy;

  GEN_XPATHSMANAGER.GetPathOfSection(XPATHSMANAGERSECTIONTYPE_ROOT, xpathroot);

  xpathsource = xpathroot;
  xpathsource.Slash_Add();
  xpathsource.Add(relativepath);

  xpathdirtmp = xpathroot;
  xpathdirtmp.Slash_Add();
  xpathdirtmp.Add(UNITTESTS_CAMWEB_CFG_DIRECTORYTMP);

  xpathcopy = xpathdirtmp;
  xpathcopy.Slash_Add();
  xpathcopy.Add(UNITTESTS_CAMWEB_CFG_NAMEFILETMP);

  // XDIR::Exist() only works with directories (opendir): Copy() already fails if the source does not exist.
  bool status = xdir->Make(xpathdirtmp);
  if(status) status = xdir->Copy(xpathsource, xpathcopy);
  if(status)
    {
      cfg.DoVariableMapping();
      cfg.DoDefault();
      status = cfg.Load(xpathcopy);
    }

  xdir->Delete(xpathdirtmp, true);
  GEN_XFACTORY.Delete_Dir(xdir);

  return status;
}


/**-------------------------------------------------------------------------------------------------------------------
*
* @fn         TEST(UNITTESTS_CAMWEB_CFG_CLASSNAME, DefaultWebServerValues)
* @brief      Without an ini file (CAMWEB_CFG::DoDefault), the web server listens on port 8080, without
*             authentication and without password. Documents today's behaviour: the password fix will change it.
* @ingroup    TESTS
*
* @return     void : does not return anything.
*
* --------------------------------------------------------------------------------------------------------------------*/
TEST(UNITTESTS_CAMWEB_CFG_CLASSNAME, DefaultWebServerValues)
{
  CAMWEB_CFG& cfg = CAMWEB_CFG::GetInstance(false);

  EXPECT_TRUE(cfg.DoVariableMapping());
  EXPECT_TRUE(cfg.DoDefault());

  EXPECT_EQ(8080, cfg.WebServer_GetPort());
  EXPECT_FALSE(cfg.WebServer_IsAuthenticatedAccess());
  EXPECT_TRUE(cfg.WebServer_GetPassword()->IsEmpty());
  EXPECT_TRUE(cfg.WebServer_GetLocalAddress()->IsEmpty());

  CAMWEB_CFG::DelInstance();
}


/**-------------------------------------------------------------------------------------------------------------------
*
* @fn         TEST(UNITTESTS_CAMWEB_CFG_CLASSNAME, LoadsWebServerSection)
* @brief      CAMWEB_CFG reads the [webserver] section of an ini file (fixture with known values, none of them real).
* @ingroup    TESTS
*
* @return     void : does not return anything.
*
* --------------------------------------------------------------------------------------------------------------------*/
TEST(UNITTESTS_CAMWEB_CFG_CLASSNAME, LoadsWebServerSection)
{
  CAMWEB_CFG& cfg = CAMWEB_CFG::GetInstance(false);

  ASSERT_TRUE(LoadCopy(cfg, UNITTESTS_CAMWEB_CFG_NAMEFILEWEBSERVER));

  EXPECT_EQ(9090, cfg.WebServer_GetPort());
  EXPECT_TRUE(cfg.WebServer_IsAuthenticatedAccess());
  EXPECT_EQ(0, cfg.WebServer_GetLocalAddress()->Compare(NL("127.0.0.1")));
  EXPECT_EQ(0, cfg.WebServer_GetPassword()->Compare(NL("contrasena_de_prueba")));

  CAMWEB_CFG::DelInstance();
}


/**-------------------------------------------------------------------------------------------------------------------
*
* @fn         TEST(UNITTESTS_CAMWEB_CFG_CLASSNAME, RepositoryIniIsSafe)
* @brief      The repository assets/camweb.ini follows the CLAUDE.md security rules: it listens only on 127.0.0.1
*             and has no password (real values go in camweb.local.ini, which is not in the repository).
* @ingroup    TESTS
*
* @return     void : does not return anything.
*
* --------------------------------------------------------------------------------------------------------------------*/
TEST(UNITTESTS_CAMWEB_CFG_CLASSNAME, RepositoryIniIsSafe)
{
  CAMWEB_CFG& cfg = CAMWEB_CFG::GetInstance(false);

  ASSERT_TRUE(LoadCopy(cfg, UNITTESTS_CAMWEB_CFG_REPOSITORYINI));

  EXPECT_EQ(0, cfg.WebServer_GetLocalAddress()->Compare(NL("127.0.0.1")));
  EXPECT_TRUE(cfg.WebServer_GetPassword()->IsEmpty());

  CAMWEB_CFG::DelInstance();
}


}
#endif
